"""Core memory normalization, deduplication, and provider-tailored export."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class MemoryItem:
    id: str
    category: str  # profile | style | workflow | constraints | context
    text: str
    tags: list[str] = field(default_factory=list)
    source: str = "manual"
    updated_at: str = ""


def _norm_key(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _make_id(text: str) -> str:
    return hashlib.sha1(_norm_key(text).encode("utf-8")).hexdigest()[:10]


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_store(path: Path) -> list[MemoryItem]:
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [MemoryItem(**item) for item in raw.get("memories", [])]


def save_store(path: Path, items: list[MemoryItem]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": 1,
        "updated_at": _now_iso(),
        "memories": [asdict(i) for i in items],
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def parse_plain_memories(raw_text: str, source: str = "import", category: str = "context") -> list[MemoryItem]:
    """Parse bullet points, numbered lists, or line-separated ChatGPT/Claude/Gemini memories."""
    items: list[MemoryItem] = []
    seen: set[str] = set()
    ts = _now_iso()
    for line in raw_text.splitlines():
        cleaned = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", line).strip()
        if not cleaned or cleaned.startswith("#"):
            continue
        key = _norm_key(cleaned)
        if key in seen:
            continue
        seen.add(key)
        inferred = category
        low = cleaned.lower()
        if any(k in low for k in ("never ", "do not ", "don't ", "avoid ", "严禁", "不要")):
            inferred = "constraints"
        elif any(k in low for k in ("concise", "tone", "bullet", "markdown", "style", "简洁", "中文")):
            inferred = "style"
        elif any(k in low for k in ("i am ", "my name", "developer", "engineer", "student", "我是")):
            inferred = "profile"
        items.append(MemoryItem(id=_make_id(cleaned), category=inferred, text=cleaned, source=source, updated_at=ts))
    return items


def merge_memories(existing: list[MemoryItem], incoming: list[MemoryItem]) -> tuple[list[MemoryItem], int]:
    by_key = {_norm_key(i.text): i for i in existing}
    added = 0
    for item in incoming:
        k = _norm_key(item.text)
        if k not in by_key:
            by_key[k] = item
            added += 1
    return list(by_key.values()), added


def export_for_provider(items: list[MemoryItem], target: str) -> str:
    grouped: dict[str, list[MemoryItem]] = {}
    for item in items:
        grouped.setdefault(item.category, []).append(item)

    order = ["profile", "style", "workflow", "constraints", "context"]
    labels = {
        "profile": "About Me",
        "style": "Response Style",
        "workflow": "Workflow & Tools",
        "constraints": "Hard Constraints",
        "context": "Additional Context",
    }

    if target == "chatgpt":
        # Respect ChatGPT Custom Instructions (~1500 char per box guidance) with compact bullets
        lines = ["[Custom Instructions — Imported via ai-memory-bridge]", ""]
        for cat in order:
            if cat in grouped:
                lines.append(f"{labels[cat]}:")
                for m in grouped[cat]:
                    lines.append(f"- {m.text}")
                lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    if target == "claude":
        lines = ["<user_preferences>"]
        for cat in order:
            if cat in grouped:
                lines.append(f"  <{cat}>")
                for m in grouped[cat]:
                    lines.append(f"    - {m.text}")
                lines.append(f"  </{cat}>")
        lines.append("</user_preferences>")
        return "\n".join(lines) + "\n"

    if target == "gemini":
        lines = ["# Saved Info for Gemini", ""]
        for cat in order:
            if cat in grouped:
                for m in grouped[cat]:
                    lines.append(f"- [{labels[cat]}] {m.text}")
        return "\n".join(lines) + "\n"

    if target in ("deepseek", "grok", "kimi", "qwen", "perplexity"):
        titles = {
            "deepseek": "Personal Preferences (DeepSeek)",
            "grok": "Custom Instructions (Grok)",
            "kimi": "个人偏好与指令 (Kimi / Moonshot)",
            "qwen": "个人偏好与指令 (Qwen / 通义千问)",
            "perplexity": "AI Profile (Perplexity)",
        }
        lines = [f"# {titles[target]}", ""]
        for cat in order:
            if cat in grouped:
                lines.append(f"## {labels[cat]}")
                for m in grouped[cat]:
                    lines.append(f"- {m.text}")
                lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    if target in ("cursor", "codex"):
        header = "---\ndescription: Personal user preferences\nalwaysApply: true\n---\n\n" if target == "cursor" else "# AGENTS.md — Personal Preferences\n\n"
        lines = []
        for cat in order:
            if cat in grouped:
                lines.append(f"## {labels[cat]}")
                for m in grouped[cat]:
                    lines.append(f"- {m.text}")
                lines.append("")
        return header + "\n".join(lines).rstrip() + "\n"

    raise ValueError(f"Unsupported target: {target}")
