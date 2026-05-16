"""
AI Agent Module: Text classification & summarization
Pure Python 3 standard library — no heavy NLP dependencies required.
"""

import re
import math
from collections import Counter
from typing import NamedTuple


class TextReport(NamedTuple):
    """Result container for a single text analysis."""
    index: int
    category: str          # "short_text" | "long_text"
    char_count: int
    estimated_tokens: int
    summary: str
    top_keywords: list[str]


# ---------------------------------------------------------------------------
# Token estimation (simple char-based heuristic)
# ---------------------------------------------------------------------------

def estimate_tokens(text: str, method: str = "char_ratio") -> int:
    """Estimate token count without requiring tiktoken.

    Methods:
      - "char_ratio": ~1 token per 1.6 Chinese chars or 4 English chars
      - "word_count":  rough word-level split (fallback)
    """
    if method == "word_count":
        return len(text.split())
    # default: mixed Chinese / English heuristic
    chinese_chars = len(re.findall(r'[一-鿿]', text))
    other_chars = len(text) - chinese_chars
    return int(chinese_chars / 1.6 + other_chars / 4.0)


def estimate_tokens_tiktoken(text: str, model: str = "gpt-4o") -> int:
    """Accurate token count using tiktoken (requires: pip install tiktoken)."""
    try:
        import tiktoken
        enc = tiktoken.encoding_for_model(model)
        return len(enc.encode(text))
    except ImportError:
        return estimate_tokens(text)
    except Exception:
        return estimate_tokens(text)


# ---------------------------------------------------------------------------
# Text classification
# ---------------------------------------------------------------------------

SHORT_THRESHOLD = 200   # characters
LONG_THRESHOLD = 800    # characters


def classify_text(text: str) -> str:
    """Classify text as 'short_text', 'medium_text', or 'long_text'."""
    length = len(text.strip())
    if length <= SHORT_THRESHOLD:
        return "short_text"
    elif length <= LONG_THRESHOLD:
        return "medium_text"
    else:
        return "long_text"


# ---------------------------------------------------------------------------
# Keyword extraction (TF-based)
# ---------------------------------------------------------------------------

STOP_WORDS = set(
    "的 了 在 是 我 有 和 就 不 人 都 一 一个 上 也 很 到 说 要 去 你 "
    "会 着 没有 看 好 自己 这 他 她 它 们 那 些 什么 而 为 所以 因为 "
    "可以 这个 那个 如果 虽然 但是 然而 然后 还 又 再 与 或 且 之 "
    "the a an is are was were be been being have has had do does did "
    "will would shall should may might must can could in on at to for "
    "of with by from about as into through during before after above "
    "below between under over up down out off this that these those "
    "it its he she they we you i me my we us our".split()
)


def extract_keywords(text: str, top_n: int = 5) -> list[str]:
    """Extract top-N keywords by word frequency (TF)."""
    words = re.findall(r'[一-鿿]+|[a-zA-Z]+', text.lower())
    filtered = [w for w in words if w not in STOP_WORDS and len(w) > 1]
    counter = Counter(filtered)
    return [word for word, _ in counter.most_common(top_n)]


# ---------------------------------------------------------------------------
# Extractive summarization (sentence scoring)
# ---------------------------------------------------------------------------

def split_sentences(text: str) -> list[str]:
    """Split text into sentences (Chinese + English punctuation)."""
    return re.split(r'(?<=[。！？.!?\n])\s*', text)


def score_sentence(sentence: str, keywords: list[str]) -> float:
    """Score a sentence by keyword presence + position + length penalty."""
    words = set(re.findall(r'[一-鿿]+|[a-zA-Z]+', sentence.lower()))
    kw_hits = sum(1 for kw in keywords if kw in words)
    length = max(len(sentence), 1)
    return kw_hits * 10.0 + 1.0 / math.log(length + 1)


def generate_summary(text: str, num_sentences: int = 2) -> str:
    """Generate extractive summary by scoring and selecting top sentences."""
    sentences = split_sentences(text)
    valid = [s.strip() for s in sentences if len(s.strip()) > 5]
    if not valid:
        return text[:200].strip()

    if len(valid) <= num_sentences:
        return " ".join(valid)

    keywords = extract_keywords(text, top_n=8)
    scored = [(score_sentence(s, keywords), s) for s in valid]
    scored.sort(key=lambda x: x[0], reverse=True)

    # Preserve original order of selected sentences
    selected = {s for _, s in scored[:num_sentences]}
    ordered = [s for s in valid if s in selected]
    return "。".join(ordered) + "。"


# ---------------------------------------------------------------------------
# Main agent pipeline
# ---------------------------------------------------------------------------

def analyze_text(text: str, index: int = 0) -> TextReport:
    """Run the full analysis pipeline on a single text block."""
    text = text.strip()
    category = classify_text(text)
    char_count = len(text)
    tokens = estimate_tokens(text)
    summary = generate_summary(text) if category in ("medium_text", "long_text") else text
    keywords = extract_keywords(text, top_n=5)
    return TextReport(index, category, char_count, tokens, summary, keywords)


def analyze_file(filepath: str) -> list[TextReport]:
    """Load a text file, split by blank lines, and analyze each block."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    blocks = [b.strip() for b in content.split("\n\n") if b.strip()]
    results = []
    for i, block in enumerate(blocks, 1):
        results.append(analyze_text(block, i))
    return results


# ---------------------------------------------------------------------------
# Token accounting for large-scale processing (extension)
# ---------------------------------------------------------------------------

class TokenTracker:
    """Track token usage across multiple agent runs — useful for API billing.

    Usage::

        tracker = TokenTracker()
        tracker.record_input("prompt text ...")
        tracker.record_output("response text ...")
        print(tracker.report())
    """

    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0

    def record_input(self, text: str):
        self.input_tokens += estimate_tokens(text)

    def record_output(self, text: str):
        self.output_tokens += estimate_tokens(text)

    @property
    def total(self) -> int:
        return self.input_tokens + self.output_tokens

    def report(self) -> str:
        return (
            f"Token Usage Report\n"
            f"  Input:  {self.input_tokens:>8,} tokens\n"
            f"  Output: {self.output_tokens:>8,} tokens\n"
            f"  Total:  {self.total:>8,} tokens"
        )
