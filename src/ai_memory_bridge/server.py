"""Zero-dependency local Web Studio for ai-memory-bridge (v0.3.0)."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .core import export_for_provider, load_store, merge_memories, parse_plain_memories, save_store

HTML_PAGE = r"""<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ai-memory-bridge</title>
<style>
  :root[data-theme="light"] {
    --canvas: #ffffff;
    --panel: #f4f6f9;
    --hover: #e9eef5;
    --selected: #dfe7f2;
    --border: #e2e8f0;
    --border-strong: #cbd5e1;
    --ink: #0f172a;
    --ink-2: #475569;
    --ink-3: #64748b;
    --accent: #0f766e;
    --accent-hover: #115e59;
    --warn: #b45309;
  }
  :root[data-theme="dark"] {
    --canvas: #0f1419;
    --panel: #151c24;
    --hover: #1d2733;
    --selected: #233140;
    --border: #253140;
    --border-strong: #334155;
    --ink: #f1f5f9;
    --ink-2: #94a3b8;
    --ink-3: #64748b;
    --accent: #14b8a6;
    --accent-hover: #2dd4bf;
    --warn: #f59e0b;
  }
  * { box-sizing: border-box; }
  html, body { height: 100%; margin: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
    background: var(--canvas);
    color: var(--ink);
    display: flex;
    flex-direction: column;
    font-size: 14px;
    -webkit-font-smoothing: antialiased;
  }
  :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  header {
    height: 54px;
    padding: 0 24px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .brand { font-weight: 600; font-size: 14.5px; display: flex; align-items: center; gap: 8px; }
  .brand-dot { width: 9px; height: 9px; border-radius: 3px; background: var(--accent); }
  .grid { flex: 1; display: grid; grid-template-columns: 1.15fr 1fr; min-height: 0; }
  .pane { padding: 24px 28px; overflow-y: auto; border-right: 1px solid var(--border); }
  .pane:last-child { border-right: none; background: var(--panel); }
  h2 { margin: 0 0 4px; font-size: 18px; font-weight: 600; letter-spacing: -0.015em; }
  .sub { font-size: 13px; color: var(--ink-3); margin-bottom: 16px; }
  textarea {
    width: 100%; min-height: 94px; padding: 10px 12px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--canvas); color: var(--ink);
    font-family: inherit; font-size: 13.5px; line-height: 1.5; resize: vertical;
  }
  .bar { display: flex; gap: 8px; align-items: center; justify-content: space-between; margin: 10px 0 18px; }
  .btn {
    border: 1px solid var(--border); background: var(--canvas); color: var(--ink);
    border-radius: 7px; padding: 6px 12px; font-size: 12.5px; font-weight: 500; cursor: pointer;
  }
  .btn:hover { background: var(--hover); border-color: var(--border-strong); }
  .btn.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
  .btn.primary:hover { background: var(--accent-hover); }
  .tabs { display: flex; gap: 4px; margin-bottom: 14px; flex-wrap: wrap; }
  .tab {
    border: none; background: transparent; color: var(--ink-2);
    font-size: 12.5px; padding: 5px 10px; border-radius: 6px; cursor: pointer; font-weight: 500;
  }
  .tab:hover { background: var(--hover); color: var(--ink); }
  .tab.active { background: var(--selected); color: var(--ink); font-weight: 600; }
  .mem-item {
    padding: 11px 4px; border-bottom: 1px solid var(--border);
    display: flex; align-items: flex-start; justify-content: space-between; gap: 12px;
  }
  .mem-cat { font-size: 11.5px; color: var(--ink-3); font-weight: 500; margin-bottom: 2px; text-transform: capitalize; }
  .mem-text { font-size: 13.5px; line-height: 1.55; }
  .del {
    border: none; background: transparent; color: var(--ink-3);
    cursor: pointer; font-size: 12px; padding: 3px 7px; border-radius: 5px;
  }
  .del:hover { background: var(--hover); color: var(--ink); }
  .meter-wrap { margin-bottom: 12px; }
  .meter-row { display: flex; justify-content: space-between; font-size: 12px; color: var(--ink-3); margin-bottom: 4px; font-variant-numeric: tabular-nums; }
  .meter { height: 4px; border-radius: 99px; background: var(--border); overflow: hidden; }
  .meter-fill { height: 100%; background: var(--accent); transition: width .15s ease; }
  .meter-fill.warn { background: var(--warn); }
  pre {
    margin: 0; padding: 16px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--canvas); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 12.5px; line-height: 1.6; white-space: pre-wrap; word-break: break-word;
  }
  .toast {
    position: fixed; bottom: 18px; right: 22px; background: var(--ink); color: var(--canvas);
    padding: 8px 14px; border-radius: 7px; font-size: 12.5px;
    opacity: 0; transform: translateY(6px); transition: all .16s ease; pointer-events: none;
  }
  .toast.show { opacity: 1; transform: translateY(0); }
  @media (max-width: 820px) { .grid { grid-template-columns: 1fr; } .pane { border-right: none; border-bottom: 1px solid var(--border); } }
</style>
</head>
<body>
<header>
  <div class="brand"><span class="brand-dot"></span><span>ai-memory-bridge</span></div>
  <button class="btn" id="themeBtn">Dark</button>
</header>
<div class="grid">
  <section class="pane">
    <h2>Personal memory</h2>
    <div class="sub">Paste bullet points from ChatGPT, Claude, or Gemini to categorize and deduplicate locally.</div>
    <textarea id="inputText" placeholder="- I am a Python developer focused on local-first tools.&#10;- Keep answers concise with runnable code examples.&#10;- Never write large files to C: drive."></textarea>
    <div class="bar">
      <span class="sub" style="margin:0" id="totalCount">0 memories</span>
      <button class="btn primary" id="importBtn">Add memories</button>
    </div>
    <div class="tabs" id="catTabs">
      <button class="tab active" data-c="all">All</button>
      <button class="tab" data-c="profile">Profile</button>
      <button class="tab" data-c="style">Style</button>
      <button class="tab" data-c="workflow">Workflow</button>
      <button class="tab" data-c="constraints">Constraints</button>
      <button class="tab" data-c="context">Context</button>
    </div>
    <div id="memList"></div>
  </section>
  <section class="pane">
    <h2>Provider export</h2>
    <div class="sub">Tailored output ready to paste into each platform's settings.</div>
    <div class="bar" style="margin-top:0">
      <div class="tabs" id="targetTabs" style="margin:0">
        <button class="tab active" data-t="chatgpt">ChatGPT</button>
        <button class="tab" data-t="claude">Claude XML</button>
        <button class="tab" data-t="gemini">Gemini</button>
      </div>
      <button class="btn primary" id="copyBtn">Copy export</button>
    </div>
    <div class="meter-wrap">
      <div class="meter-row"><span id="meterLabel">ChatGPT custom instructions budget</span><span id="charCount">0 / 1500 chars</span></div>
      <div class="meter"><div class="meter-fill" id="meterFill" style="width:0%"></div></div>
    </div>
    <pre id="exportPreview"></pre>
  </section>
</div>
<div class="toast" id="toast"></div>
<script>
let activeCat = 'all', activeTarget = 'chatgpt', allItems = [];
function esc(s){ return String(s||'').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function toast(m){ const t=document.getElementById('toast'); t.textContent=m; t.classList.add('show'); setTimeout(()=>t.classList.remove('show'),2000); }
async function refresh() {
  allItems = await (await fetch('/api/memories')).json();
  document.getElementById('totalCount').textContent = `${allItems.length} memories`;
  const filtered = activeCat === 'all' ? allItems : allItems.filter(i => i.category === activeCat);
  document.getElementById('memList').innerHTML = filtered.map(i => `
    <div class="mem-item">
      <div><div class="mem-cat">${esc(i.category)}</div><div class="mem-text">${esc(i.text)}</div></div>
      <button class="del" onclick="delItem('${esc(i.id)}')">Remove</button>
    </div>`).join('') || '<div class="sub" style="padding:18px 0">No memories saved in this category yet.</div>';
  const txt = await (await fetch(`/api/export?target=${activeTarget}`)).text();
  document.getElementById('exportPreview').textContent = txt;
  const limit = activeTarget === 'chatgpt' ? 1500 : 4000;
  const pct = Math.min(100, Math.round((txt.length / limit) * 100));
  document.getElementById('charCount').textContent = `${txt.length} / ${limit} chars`;
  const fill = document.getElementById('meterFill');
  fill.style.width = `${pct}%`;
  fill.classList.toggle('warn', txt.length > limit);
}
async function delItem(id) {
  await fetch(`/api/delete?id=${encodeURIComponent(id)}`, { method: 'POST' });
  toast('Removed');
  refresh();
}
document.getElementById('importBtn').addEventListener('click', async () => {
  const txt = document.getElementById('inputText').value.trim();
  if (!txt) return;
  const r = await (await fetch('/api/import', { method: 'POST', body: txt })).json();
  document.getElementById('inputText').value = '';
  toast(`Added ${r.added} memories`);
  refresh();
});
document.getElementById('copyBtn').addEventListener('click', async () => {
  await navigator.clipboard.writeText(document.getElementById('exportPreview').textContent);
  toast('Copied');
});
document.querySelectorAll('#catTabs .tab').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('#catTabs .tab').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); activeCat = b.dataset.c; refresh();
}));
document.querySelectorAll('#targetTabs .tab').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('#targetTabs .tab').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); activeTarget = b.dataset.t; refresh();
}));
document.getElementById('themeBtn').addEventListener('click', e => {
  const root = document.documentElement;
  const next = root.dataset.theme === 'light' ? 'dark' : 'light';
  root.dataset.theme = next;
  e.target.textContent = next === 'light' ? 'Dark' : 'Light';
});
refresh();
</script>
</body>
</html>
"""


def serve_studio(store_path: Path, host: str = "127.0.0.1", port: int = 8766) -> None:
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: bytes, ctype: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            if parsed.path == "/":
                self._send(200, HTML_PAGE.encode("utf-8"), "text/html; charset=utf-8")
            elif parsed.path == "/api/memories":
                items = [
                    {"id": m.id, "category": m.category, "text": m.text, "source": m.source}
                    for m in load_store(store_path)
                ]
                self._send(200, json.dumps(items, ensure_ascii=False).encode("utf-8"), "application/json")
            elif parsed.path == "/api/export":
                target = qs.get("target", ["chatgpt"])[0]
                if target not in ("chatgpt", "claude", "gemini"):
                    self._send(400, b"Invalid target", "text/plain")
                    return
                txt = export_for_provider(load_store(store_path), target)
                self._send(200, txt.encode("utf-8"), "text/plain; charset=utf-8")
            else:
                self._send(404, b"Not found", "text/plain")

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            if parsed.path == "/api/import":
                length = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(length).decode("utf-8", errors="ignore")
                existing = load_store(store_path)
                incoming = parse_plain_memories(raw, source="web-studio")
                merged, added = merge_memories(existing, incoming)
                save_store(store_path, merged)
                self._send(200, json.dumps({"added": added, "total": len(merged)}).encode("utf-8"), "application/json")
            elif parsed.path == "/api/delete":
                mid = qs.get("id", [""])[0]
                items = [m for m in load_store(store_path) if m.id != mid]
                save_store(store_path, items)
                self._send(200, json.dumps({"total": len(items)}).encode("utf-8"), "application/json")
            else:
                self._send(404, b"Not found", "text/plain")

        def log_message(self, format: str, *args) -> None:
            pass

    server = ThreadingHTTPServer((host, port), Handler)
    print(f"ai-memory-bridge studio running at http://{host}:{port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
