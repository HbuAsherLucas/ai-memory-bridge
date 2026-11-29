# ai-memory-bridge（中文说明）

[English README](README.md) · [PyPI](https://pypi.org/project/ai-memory-bridge/)

**你的个人 AI 记忆应该属于你自己，而不是被锁在单一厂商里。**

`ai-memory-bridge` 是一个零外部依赖的本地命令行与可视化工作台，用于统一导入、去重、分类、Git 版本管理你的个人 AI 记忆与偏好，并一键导出适配 **ChatGPT Custom Instructions**、**Claude XML `<user_preferences>`** 和 **Gemini Saved Info** 的干净文本。

## 快速上手

```bash
pip install ai-memory-bridge

# 1. 从文本导入并自动分类去重
ai-memory-bridge import my_memories.txt --source chatgpt

# 2. 命令行一键导出给三家平台
ai-memory-bridge export --target chatgpt
ai-memory-bridge export --target claude
ai-memory-bridge export --target gemini

# 3. 启动本地极简双栏 Web 工作台（127.0.0.1:8766，实时字数统计 + 一键复制）
ai-memory-bridge serve
```

## 开源协议
MIT — 详见 [LICENSE](LICENSE)。
