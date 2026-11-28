from pathlib import Path

from ai_memory_bridge.cli import main


def test_import_dedupe_and_export_all_providers(tmp_path: Path):
    store = str(tmp_path / "mem.json")
    raw = tmp_path / "chatgpt_memories.txt"
    raw.write_text(
        "- I am a Python backend engineer.\n"
        "- Keep responses concise and direct.\n"
        "- Never write large files to C: drive.\n"
        "- Keep responses concise and direct.\n",
        encoding="utf-8",
    )
    assert main(["--store", store, "import", str(raw), "--source", "chatgpt"]) == 0
    for target, marker in [
        ("chatgpt", "Custom Instructions"),
        ("claude", "<user_preferences>"),
        ("gemini", "Saved Info for Gemini"),
    ]:
        out = tmp_path / f"{target}.txt"
        assert main(["--store", store, "export", "--target", target, "--out", str(out)]) == 0
        text = out.read_text(encoding="utf-8")
        assert marker in text
        assert "Python backend engineer" in text
        assert "Never write large files to C: drive" in text
