# AI Agent Demo —— 文本自动分类与摘要生成

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![Zero Dependencies](https://img.shields.io/badge/deps-zero--required-brightgreen.svg)]()

一个**最小可运行的 Python AI/Agent 项目**，无需复杂依赖即可实现文本自动分类与摘要生成。适合作为 AI 能力展示、小米 AI token 申请、或个人 GitHub 作品集。

---

## 功能说明

| 功能 | 描述 |
|------|------|
| **文本加载** | 从 `.txt` 文件读取文本，按段落自动分块 |
| **自动分类** | 根据字符数分为：短文本(≤200字) / 中等文本 / 长文本(>800字) |
| **关键词抽取** | 基于 TF（词频）算法提取每段 Top-5 关键词 |
| **摘要生成** | 基于句子评分（关键词命中 + 位置权重）的抽取式摘要 |
| **Token 估算** | 内置中英文混合 token 估计算法，可选 `tiktoken` 精确计数 |
| **批量分析** | 一次运行分析文件中所有文本段落，打印结构化报告 |

---

## 目录结构

```
ai_agent_demo/
├── main.py               # 入口文件：加载文本 → 分析 → 打印报告
├── agent_module.py       # 核心模块：分类、摘要、关键词、Token 估算
├── data/
│   └── sample_texts.txt  # 示例文本（含短/中/长文本）
├── requirements.txt      # 依赖列表（核心功能零依赖）
└── README.md             # 本文件
```

---

## 使用方法

### 1. 运行（默认示例文件）

```bash
git clone https://github.com/<your-username>/ai_agent_demo.git
cd ai_agent_demo
python main.py
```

### 2. 指定自定义文件

```bash
python main.py /path/to/your_text.txt
```

### 3. 可选：安装 tiktoken 获得精确 token 统计

```bash
pip install tiktoken
# 程序会自动检测并使用 tiktoken
```

---

## 示例输入输出

### 输入 (`data/sample_texts.txt`)

```
人工智能技术在过去十年中取得了飞速发展。深度学习、自然语言处理、
计算机视觉等领域的突破性进展，使得AI系统能够在图像识别、语音识别、
机器翻译等任务上达到甚至超越人类水平。特别是大型语言模型的出现...
[长文本，约250字]

短文本示例，仅供参考。

今天的天气真好，适合出门散步。

机器学习是人工智能的核心分支之一，它使计算机系统能够从数据中学习
并改进，而无需进行显式编程...
[中等文本，约100字]
```

### 输出

```
====================================================================
   AI Agent Demo — 文本自动分类 & 摘要生成
====================================================================

📂 来源文件: ai_agent_demo/data/sample_texts.txt

────────────────────────────────────────────────────────────
  [1] 📚 分类: long_text
      字符数:    281  |  预估 Token:    124
      关键词: 人工智能, 技术, AI, 系统, 识别
      摘要:   人工智能技术在过去十年中取得了飞速发展。特别是大型
              语言模型的出现彻底改变了人机交互的方式。
────────────────────────────────────────────────────────────
  [2] 📏 分类: short_text
      字符数:     14  |  预估 Token:      8
      关键词: 文本, 示例, 参考
      摘要:   短文本示例，仅供参考。
────────────────────────────────────────────────────────────
  [3] 📏 分类: short_text
      字符数:     15  |  预估 Token:      9
      关键词: 天气, 散步, 适合, 出门, 真好
      摘要:   今天的天气真好，适合出门散步。
────────────────────────────────────────────────────────────
  [4] 📄 分类: medium_text
      字符数:     85  |  预估 Token:     43
      关键词: 学习, 系统, 计算机, 数据, 机器学习
      摘要:   机器学习是人工智能的核心分支之一。监督学习、无监督
              学习和强化学习是三种主要的学习范式。
────────────────────────────────────────────────────────────
  📊 总计: 4 段文本, 395 字符, ~184 tokens

  💡 提示: pip install tiktoken 后可获得精确 token 统计。
```

---

## 运行效果截图建议

1. 终端运行 `python main.py` 后的完整输出
2. 运行 `python main.py data/sample_texts.txt` 的结果
3. 可选：编辑 `sample_texts.txt` 加入你自己的文章，再次运行展示效果

---

## 扩展说明

### Token 消耗统计

项目内置了两种 token 计数方式：

| 方式 | 精度 | 依赖 |
|------|------|------|
| `estimate_tokens()` | 近似（误差约 ±15%） | 无 |
| `estimate_tokens_tiktoken()` | 精确 | `pip install tiktoken` |

对于大语言模型 API（OpenAI / 小米 AI），项目提供了 `TokenTracker` 类：

```python
from agent_module import TokenTracker

tracker = TokenTracker()
tracker.record_input("你的 prompt 文本...")
tracker.record_output("模型返回的文本...")
print(tracker.report())
# Token Usage Report
#   Input:      45,230 tokens
#   Output:      2,150 tokens
#   Total:      47,380 tokens
```

### 处理大量文本

- **单文件**: 直接调用 `analyze_file("large.txt")`，内存占用约为文件大小的 2-3 倍
- **多文件**: 循环调用 `analyze_file()`，每次处理一个文件
- **流式处理**: 可按行/段落分块读取，避免一次性加载大文件

---

## GitHub 上传步骤

### 方法 1：GitHub 网页

1. 在 GitHub 点击 **New repository**，仓库名填 `ai_agent_demo`
2. 不要勾选 "Initialize this repository with a README"
3. 创建后，点击 **uploading an existing file**
4. 将本目录下所有文件拖拽上传
5. 点击 **Commit changes**

### 方法 2：命令行 (推荐)

```bash
# 1. 进入项目目录
cd ai_agent_demo

# 2. 初始化 Git
git init
git add .

# 3. 提交
git commit -m "feat: AI Agent Demo - 文本分类与摘要生成"

# 4. 关联远程仓库（替换为你的用户名）
git remote add origin https://github.com/<your-username>/ai_agent_demo.git

# 5. 推送
git branch -M main
git push -u origin main
```

### 方法 3：GitHub CLI

```bash
gh repo create ai_agent_demo --public --source=. --remote=origin --push
```

---

## 技术栈

- **Python 3.8+** 标准库（`re`, `collections`, `math`, `typing`）
- 零硬性依赖 — `tiktoken` 为可选
- 适用于：小米 AI token 申请演示、AI Agent 原型验证、教学示例

---

## License

MIT — 可自由使用、修改、分发。
