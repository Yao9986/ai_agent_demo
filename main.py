#!/usr/bin/env python3
"""
AI Agent Demo — 文本自动分类与摘要生成
=========================================
入口文件：加载文本 → 逐段分析 → 打印报告。

用法:
    python main.py                          # 使用默认示例文件
    python main.py <your_file.txt>          # 指定自定义文本文件
    python main.py --help                   # 查看帮助
"""

import sys
import os

from agent_module import analyze_file, estimate_tokens_tiktoken


def print_header():
    print("=" * 68)
    print("   AI Agent Demo -- Text Classification & Summarization")
    print("=" * 68)


def print_report(results, filepath: str):
    """Pretty-print analysis results."""
    print(f"\n[Source] {filepath}\n")

    total_chars = 0
    total_tokens = 0

    cat_icon = {"short_text": "[S]", "medium_text": "[M]", "long_text": "[L]"}

    for r in results:
        print(f"{'─' * 60}")
        print(f"  [{r.index}] {cat_icon.get(r.category, '[M]')} Category: {r.category}")
        print(f"      Chars: {r.char_count:>6}  |  Est. Tokens: {r.estimated_tokens:>6}")
        print(f"      Keywords: {', '.join(r.top_keywords[:8])}")
        summary_preview = r.summary[:120] + ('...' if len(r.summary) > 120 else '')
        print(f"      Summary:  {summary_preview}")
        total_chars += r.char_count
        total_tokens += r.estimated_tokens

    print(f"\n{'─' * 60}")
    print(f"  >> Total: {len(results)} blocks, {total_chars:,} chars, ~{total_tokens:,} tokens\n")

    print(f"  Tip: pip install tiktoken for accurate token counting.")
    print(f"      Current method: char-ratio estimation (CN 1.6char/tok, EN 4char/tok).")

    # Show tiktoken comparison if available
    try:
        import tiktoken
        all_text = ""
        for r in results:
            all_text += r.summary + "\n"
        accurate = estimate_tokens_tiktoken(all_text)
        print(f"\n  >> tiktoken accurate count: {accurate} tokens (summaries only)")
    except ImportError:
        pass


def main():
    # Determine input file
    if len(sys.argv) > 1:
        if sys.argv[1] in ("--help", "-h"):
            print(__doc__)
            return
        filepath = sys.argv[1]
    else:
        filepath = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "data", "sample_texts.txt"
        )

    if not os.path.exists(filepath):
        print(f"[ERROR] File not found: {filepath}")
        print(f"        Usage: python main.py <file_path>")
        sys.exit(1)

    print_header()
    results = analyze_file(filepath)
    print_report(results, filepath)


if __name__ == "__main__":
    main()
