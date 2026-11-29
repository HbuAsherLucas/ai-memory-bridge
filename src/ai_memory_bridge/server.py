"""Zero-dependency calm editorial Web Studio for ai-memory-bridge."""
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
    --bg: #ffffff;
    --sidebar: #f7f6f3;
    --hover: #efefeb;
    --active: #e7e5de;
    --border: #e6e4dd;
    --border-strong: #cfccc2;
    --ink: #1f1e1b;
    --ink-2: #57534e;
    --ink-3: #8c877d;
    --code-bg: #f4f3ef;
    --btn-bg: #1f1e1b;
    --btn-ink: #ffffff;
  }
  :root[data-theme="dark"] {
    --bg: #161615;
    --sidebar: #1c1c1a;
    --hover: #252522;
    --active: #2e2e2a;
    --border: #2c2c28;
    --border-strong: #40403a;
    --ink: #ecebe6;
    --ink-2: #a8a69e;
    --ink-3: #737169;
    --code-bg: #1e1e1c;
    --btn-bg: #ecebe6;
    --btn-ink: #161615;
  }
  * { box-sizing: border-box; }
  html, body { height: 100%; margin: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--ink);
    display: flex;
    flex-direction: column;
    font-size: 14px;
    -webkit-font-smoothing: antialiased;
  }
  header {
    height: 52px;
    padding: 0 24px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--bg);
  }
  .brand { font-weight: 600; display: flex; align-items: center; gap: 8px; }
  .mark { width: 8px; height: 8px; border-radius: 2px; background: var(--ink); }
  .grid {
    flex: 1;
    display: grid;
    grid-template-columns: 1.15fr 1fr;
    min-height: 0;
  }
  .pane {
    padding: 24px 28px;
    overflow-y: auto;
    border-right: 1px solid var(--border);
  }
  .pane:last-child { border-right: none; background: var(--sidebar); }
  h2 {
    margin: 0 0 6px;
    font-family: Georgia, "Iowan Old Style", serif;
    font-size: 20px;
    font-weight: 600;
  }
  .sub { font-size: 12.5px; color: var(--ink-3); margin-bottom: 16px; }
  textarea {
    width: 100%;
    min-height: 92px;
    padding: 10px 12px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--ink);
    font-family: inherit;
    font-size: 13.5px;
    resize: vertical;
    outline: none;
  }
  textarea:focus { border-color: var(--border-strong); }
  .bar { display: flex; gap: 8px; align-items: center; justify-content: space-between; margin: 10px 0 18px; }
  .btn {
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--ink);
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 12.5px;
    font-weight: 500;
    cursor: pointer;
  }
  .btn:hover { background: var(--hover); border-color: var(--border-strong); }
  .btn.solid { background: var(--btn-bg); color: var(--btn-ink); border-color: var(--btn-bg); }
  .tabs { display: flex; gap: 4px; margin-bottom: 14px; flex-wrap: wrap; }
  .tab {
    border: none;
    background: transparent;
    color: var(--ink-2);
    font-size: 12px;
    padding: 5px 10px;
    border-radius: 5px;
    cursor: pointer;
    font-weight: 500;
  }
  .tab:hover { background: var(--hover); color: var(--ink); }
  .tab.active { background: var(--active); color: var(--ink); font-weight: 600; }
  .mem-item {
    padding: 10px 12px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
  }
  .mem-cat {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--ink-3);
    font-weight: 600;
    margin-bottom: 2px;
  }
  .mem-text { font-size: 13.5px; line-height: 1.5; }
  .del {
    border: none;
    background: transparent;
    color: var(--ink-3);
    cursor: pointer;
    font-size: 12px;
    padding: 2px 6px;
    border-radius: 4px;
  }
  .del:hover { background: var(--hover); color: var(--ink); }
  pre {
    margin: 0;
    padding: 16px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--bg);
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 12.5px;
    line-height: 1.6;
    white-space: pre-wrap;
    word-break: break-word;
  }
  .meta-count { font-size: 11.5px; color: var(--ink-3); font-variant-numeric: tabular-nums; }
  .toast {
    position: fixed; bottom: 18px; right: 22px;
    background: var(--ink); color: var(--bg);
    padding: 8px 14px; border-radius: 6px; font-size: 12.5px;
    opacity: 0; transform: translateY(6px); transition: all .18s ease; pointer-events: none;
  }
  .toast.show { opacity: 1; transform: translateY(0); }
</style>
</head>
<body>
<header>
  <div class="brand"><span class="mark"></span><span>ai-memory-bridge</span></div>
  <button class="btn" id="themeBtn">Dark</button>
</header>
<div class="grid">
  <section class="pane">
    <h2>Personal AI Memory</h2>
    <div class="sub">Paste bullet points from ChatGPT, Claude, or Gemini — automatically categorized and deduplicated locally.</div>
    <textarea id="inputText" placeholder="- I am a Python developer focused on local-first tools.&#10;- Keep answers concise with runnable code examples.&#10;- Never write large files to C: drive."></textarea>
    <div class="bar">
      <span class="meta-count" id="totalCount">0 items</span>
      <button class="btn solid" id="importBtn">Parse &amp; Add</button>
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
    <h2>Provider Export</h2>
    <div class="sub">Ready-to-paste blocks tailored for each platform.</div>
    <div class="bar" style="margin-top:0">
      <div class="tabs" id="targetTabs" style="margin:0">
        <button class="tab active" data-t="chatgpt">ChatGPT</button>
        <button class="tab" data-t="claude">Claude XML</button>
        <button class="tab" data-t="gemini">Gemini</button>
      </div>
      <div style="display:flex;align-items:center;gap:10px">
        <span class="meta-count" id="charCount">0 chars</span>
        <button class="btn solid" id="copyBtn">Copy</button>
      </div>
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
  document.getElementById('totalCount').textContent = `${allItems.length} item(s)`;
  const filtered = activeCat === 'all' ? allItems : allItems.filter(i => i.category === activeCat);
  document.getElementById('memList').innerHTML = filtered.map(i => `
    <div class="mem-item">
      <div><div class="mem-cat">${esc(i.category)}</div><div class="mem-text">${esc(i.text)}</div></div>
      <button class="del" onclick="delItem('${esc(i.id)}')">Remove</button>
    </div>`).join('') || '<div class="sub" style="padding:20px 0">No memories in this category yet.</div>';
  const txt = await (await fetch(`/api/export?target=${activeTarget}`)).text();
  document.getElementById('exportPreview').textContent = txt;
  document.getElementById('charCount').textContent = `${txt.length} chars`;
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
  toast(`Added ${r.added} item(s)`);
  refresh();
});
document.getElementById('copyBtn').addEventListener('click', async () => {
  await navigator.clipboard.writeText(document.getElementById('exportPreview').textContent);
  toast('Copied to clipboard');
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
