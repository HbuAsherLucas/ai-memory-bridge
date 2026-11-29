# Contributing to ai-memory-bridge

Thank you for your interest in contributing!

## Development Setup

`ash
git clone https://github.com/HbuAsherLucas/ai-memory-bridge.git
cd ai-memory-bridge
python -m venv .venv
pip install -e ".[dev]"
pytest -v
`

## Guidelines
- Keep runtime dependencies minimal (zero external dependencies preferred).
- Add unit tests for every bug fix or new feature.
- Ensure pytest -v passes cleanly before opening a pull request.