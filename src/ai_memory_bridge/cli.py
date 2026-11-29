"""CLI for ai-memory-bridge: add | import | list | export."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import export_for_provider, load_store, merge_memories, parse_plain_memories, save_store
from .server import serve_studio


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ai-memory-bridge",
        description="Portable personal AI memory & custom instructions vault across ChatGPT, Claude, and Gemini.",
    )
    parser.add_argument("--store", default="memories.json", help="Path to local JSON memory store.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add one memory item.")
    p_add.add_argument("text", help="Memory or preference statement.")
    p_add.add_argument("--category", choices=["profile", "style", "workflow", "constraints", "context"], default="context")

    p_imp = sub.add_parser("import", help="Import bulleted/line-separated memories from a .txt or .md file.")
    p_imp.add_argument("file", help="Path to text/markdown file.")
    p_imp.add_argument("--source", default="import", help="Origin label (e.g. chatgpt, claude, gemini).")

    sub.add_parser("list", help="List all stored memories grouped by category.")

    p_exp = sub.add_parser("export", help="Export formatted memories for 10+ AI platforms.")
    p_exp.add_argument(
        "--target",
        choices=["chatgpt", "claude", "gemini", "deepseek", "grok", "kimi", "qwen", "perplexity", "cursor", "codex"],
        required=True,
    )
    p_exp.add_argument("--out", help="Optional output file path (prints to stdout if omitted).")

    p_srv = sub.add_parser("serve", help="Start local calm editorial Web Studio (127.0.0.1:8766).")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8766)

    args = parser.parse_args(argv)
    store_path = Path(args.store)

    if args.command == "add":
        existing = load_store(store_path)
        incoming = parse_plain_memories(args.text, source="manual", category=args.category)
        merged, added = merge_memories(existing, incoming)
        save_store(store_path, merged)
        print(f"Added {added} item(s). Total: {len(merged)}.")
        return 0

    if args.command == "import":
        raw = Path(args.file).read_text(encoding="utf-8")
        existing = load_store(store_path)
        incoming = parse_plain_memories(raw, source=args.source)
        merged, added = merge_memories(existing, incoming)
        save_store(store_path, merged)
        print(f"Imported {added} new item(s) ({len(incoming) - added} duplicates skipped). Total: {len(merged)}.")
        return 0

    if args.command == "list":
        items = load_store(store_path)
        if not items:
            print("No memories stored yet.")
            return 0
        for m in items:
            print(f"[{m.category}] ({m.id}) {m.text}")
        return 0

    if args.command == "export":
        items = load_store(store_path)
        output = export_for_provider(items, args.target)
        if args.out:
            Path(args.out).write_text(output, encoding="utf-8")
            print(f"Exported {len(items)} item(s) for {args.target} -> {args.out}")
        else:
            print(output, end="")
        return 0

    if args.command == "serve":
        serve_studio(store_path, host=args.host, port=args.port)
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
