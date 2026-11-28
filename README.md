# ai-memory-bridge

[![CI](https://github.com/HbuAsherLucas/ai-memory-bridge/actions/workflows/ci.yml/badge.svg)](https://github.com/HbuAsherLucas/ai-memory-bridge/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20(stdlib%20only)-brightgreen.svg)](pyproject.toml)

**Your AI memory should belong to you, not one vendor.**

`ai-memory-bridge` is a zero-dependency local CLI that imports, deduplicates, categorizes, and version-controls your personal AI memories and preferences, then exports clean, tailored blocks ready for **ChatGPT Custom Instructions**, **Claude Profile / XML Preferences**, and **Gemini Saved Info**.

## Quickstart

```bash
git clone https://github.com/HbuAsherLucas/ai-memory-bridge.git
cd ai-memory-bridge
pip install -e .

# Import your exported ChatGPT / Claude / Gemini memory list:
ai-memory-bridge import my_memories.txt --source chatgpt

# Add a preference manually:
ai-memory-bridge add "Prefer concise answers with runnable code examples." --category style

# Export formatted preferences for each provider:
ai-memory-bridge export --target chatgpt
ai-memory-bridge export --target claude
ai-memory-bridge export --target gemini
```

## License

MIT — see [LICENSE](LICENSE).
