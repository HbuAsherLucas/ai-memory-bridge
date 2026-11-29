"""Zero-dependency bilingual desktop-grade Web Studio for ai-memory-bridge (v0.4.0)."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .core import export_for_provider, load_store, merge_memories, parse_plain_memories, save_store

HTML_PAGE = r"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ai-memory-bridge</title>
<link rel="icon" type="image/jpeg" href="/logo.jpg">
<style>
  :root[data-theme="light"] {
    --bg: #ffffff;
    --panel: #f4f6f9;
    --surface: #f8fafc;
    --hover: #e9eef5;
    --selected: #dce6f5;
    --border: #e2e8f0;
    --border-strong: #cbd5e1;
    --ink: #0f172a;
    --ink-2: #475569;
    --ink-3: #64748b;
    --accent: #0f766e;
    --accent-hover: #115e59;
    --accent-soft: #f0fdfa;
    --warn: #b45309;
    --danger: #dc2626;
    --shadow: 0 1px 2px rgba(15,23,42,0.05);
  }
  :root[data-theme="dark"] {
    --bg: #0f1419;
    --panel: #141c24;
    --surface: #18212b;
    --hover: #1d2834;
    --selected: #203242;
    --border: #253140;
    --border-strong: #334155;
    --ink: #f1f5f9;
    --ink-2: #94a3b8;
    --ink-3: #64748b;
    --accent: #14b8a6;
    --accent-hover: #2dd4bf;
    --accent-soft: rgba(20,184,166,0.14);
    --warn: #f59e0b;
    --danger: #f87171;
    --shadow: 0 1px 3px rgba(0,0,0,0.35);
  }
  * { box-sizing: border-box; }
  html, body { height: 100%; margin: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Segoe UI", Inter, Roboto, sans-serif;
    background: var(--bg);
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
    background: var(--bg);
    flex-shrink: 0;
  }
  .brand { font-weight: 700; font-size: 15px; display: flex; align-items: center; gap: 9px; }
  .brand-badge {
    width: 30px; height: 30px; border-radius: 7px; overflow: hidden;
    border: 1px solid var(--border); box-shadow: var(--shadow); flex-shrink: 0;
  }
  .brand-badge img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .head-right { display: flex; align-items: center; gap: 8px; }
  .grid { flex: 1; display: grid; grid-template-columns: 1.2fr 1fr; min-height: 0; }
  .pane { padding: 24px 28px; overflow-y: auto; border-right: 1px solid var(--border); }
  .pane:last-child { border-right: none; background: var(--panel); }
  h2 { margin: 0 0 4px; font-size: 18px; font-weight: 700; letter-spacing: -0.015em; }
  .sub { font-size: 13px; color: var(--ink-3); margin-bottom: 14px; }
  textarea {
    width: 100%; min-height: 88px; padding: 10px 12px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--surface); color: var(--ink);
    font-family: inherit; font-size: 13.5px; line-height: 1.55; resize: vertical;
  }
  .bar { display: flex; gap: 8px; align-items: center; justify-content: space-between; margin: 10px 0 16px; flex-wrap: wrap; }
  .btn {
    border: 1px solid var(--border); background: var(--bg); color: var(--ink);
    border-radius: 7px; padding: 6px 12px; font-size: 12.5px; font-weight: 500;
    cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; gap: 5px; box-shadow: var(--shadow);
  }
  .btn:hover { background: var(--hover); border-color: var(--border-strong); }
  .btn.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
  .btn.primary:hover { background: var(--accent-hover); }
  .search-input {
    width: 100%; padding: 8px 11px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--bg); color: var(--ink); font-size: 13px; margin-bottom: 10px;
  }
  .tabs { display: flex; gap: 4px; margin-bottom: 14px; flex-wrap: wrap; }
  .tab {
    border: none; background: transparent; color: var(--ink-2);
    font-size: 12.5px; padding: 5px 10px; border-radius: 6px; cursor: pointer; font-weight: 500;
  }
  .tab:hover { background: var(--hover); color: var(--ink); }
  .tab.active { background: var(--selected); color: var(--ink); font-weight: 600; }
  .mem-item {
    padding: 12px; margin-bottom: 8px; border-radius: 9px;
    border: 1px solid var(--border); background: var(--bg); box-shadow: var(--shadow);
    display: flex; align-items: flex-start; justify-content: space-between; gap: 12px;
  }
  .mem-left { flex: 1; min-width: 0; }
  .mem-top { display: flex; align-items: center; gap: 8px; margin-bottom: 5px; }
  select.cat-sel {
    font-size: 11.5px; font-weight: 600; color: var(--ink-2);
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 5px; padding: 2px 6px; cursor: pointer;
  }
  .mem-text { font-size: 13.5px; line-height: 1.55; word-break: break-word; }
  .mem-actions { display: flex; gap: 4px; flex-shrink: 0; }
  .mini-btn {
    border: none; background: transparent; color: var(--ink-3);
    cursor: pointer; font-size: 12px; padding: 4px 7px; border-radius: 5px;
  }
  .mini-btn:hover { background: var(--hover); color: var(--ink); }
  .mini-btn.del:hover { color: var(--danger); }
  .meter-wrap { margin-bottom: 12px; }
  .meter-row { display: flex; justify-content: space-between; font-size: 12px; color: var(--ink-3); margin-bottom: 5px; font-variant-numeric: tabular-nums; }
  .meter { height: 6px; border-radius: 99px; background: var(--border); overflow: hidden; }
  .meter-fill { height: 100%; background: var(--accent); transition: width .15s ease; }
  .meter-fill.warn { background: var(--warn); }
  pre {
    margin: 0; padding: 16px; border-radius: 9px; border: 1px solid var(--border);
    background: var(--bg); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 12.5px; line-height: 1.65; white-space: pre-wrap; word-break: break-word;
    box-shadow: var(--shadow);
  }
  .toast {
    position: fixed; bottom: 18px; right: 22px; background: var(--ink); color: var(--bg);
    padding: 8px 14px; border-radius: 7px; font-size: 12.5px;
    opacity: 0; transform: translateY(6px); transition: all .16s ease; pointer-events: none;
  }
  .toast.show { opacity: 1; transform: translateY(0); }
  @media (max-width: 860px) { .grid { grid-template-columns: 1fr; } .pane { border-right: none; border-bottom: 1px solid var(--border); } }
</style>
</head>
<body>
<header>
  <div class="brand"><span class="brand-badge"><img src="/logo.jpg" alt="ai-memory-bridge"></span><span>ai-memory-bridge</span></div>
  <div class="head-right">
    <a class="btn" href="/api/backup" download="memories.json" id="backupBtn">备份 JSON</a>
    <button class="btn" id="langBtn">EN</button>
    <button class="btn" id="themeBtn">深色</button>
  </div>
</header>
<div class="grid">
  <section class="pane">
    <h2 id="leftTitle">个人 AI 记忆库</h2>
    <div class="sub" id="leftSub">直接粘贴 ChatGPT、Claude 或 Gemini 里的个人偏好，自动分类去重并本地保存。</div>
    <textarea id="inputText"></textarea>
    <div class="bar">
      <span class="sub" style="margin:0" id="totalCount">0 条记忆</span>
      <button class="btn primary" id="importBtn">解析并添加</button>
    </div>
    <input class="search-input" id="searchBox" placeholder="按关键词筛选记忆...">
    <div class="tabs" id="catTabs"></div>
    <div id="memList"></div>
  </section>
  <section class="pane">
    <h2 id="rightTitle">跨平台一键导出</h2>
    <div class="sub" id="rightSub">自动适配各家平台格式，复制后直接粘贴进设置即可生效。</div>
    <div class="bar" style="margin-top:0">
      <div class="tabs" id="targetTabs" style="margin:0">
        <button class="tab active" data-t="chatgpt">ChatGPT</button>
        <button class="tab" data-t="claude">Claude</button>
        <button class="tab" data-t="gemini">Gemini</button>
        <button class="tab" data-t="deepseek">DeepSeek</button>
        <button class="tab" data-t="grok">Grok</button>
        <button class="tab" data-t="kimi">Kimi</button>
        <button class="tab" data-t="qwen">Qwen</button>
        <button class="tab" data-t="perplexity">Perplexity</button>
        <button class="tab" data-t="cursor">Cursor</button>
        <button class="tab" data-t="codex">Codex</button>
      </div>
      <div style="display:flex;gap:6px">
        <button class="btn primary" id="copyBtn">复制文本</button>
        <a class="btn" id="dlBtn" href="/api/export?target=chatgpt" download="chatgpt-memory.txt">下载</a>
      </div>
    </div>
    <div class="meter-wrap">
      <div class="meter-row"><span id="meterLabel">字符配额</span><span id="charCount">0 / 1500</span></div>
      <div class="meter"><div class="meter-fill" id="meterFill" style="width:0%"></div></div>
    </div>
    <pre id="exportPreview"></pre>
  </section>
</div>
<div class="toast" id="toast"></div>
<script>
const I18N = {
  zh: {
    backup: '备份 JSON', dark: '深色', light: '浅色',
    leftTitle: '个人 AI 记忆库', leftSub: '直接粘贴 ChatGPT、Claude 或 Gemini 里的个人偏好，自动分类去重并本地保存。',
    ph: '- 我是一名专注本地化开源工具的 Python 开发者。\n- 回答尽量简洁，直接给出可运行代码。\n- 严禁往 C 盘写大文件，统一使用 E:\\AI 目录。',
    addBtn: '解析并添加', searchPh: '按关键词筛选记忆...', count: n => `共 ${n} 条记忆`,
    rightTitle: '跨平台一键导出', rightSub: '自动适配各家平台格式，复制后直接粘贴进设置即可生效。',
    copy: '复制文本', dl: '下载', edit: '编辑', remove: '删除', empty: '当前分类下还没有记忆。',
    editPrompt: '修改记忆内容：', copied: '已复制到剪贴板 ✓', removed: '已删除', updated: '已更新',
    added: n => `新增 ${n} 条记忆`,
    cats: { all: '全部', profile: '个人背景', style: '回答风格', workflow: '工作流', constraints: '硬性约束', context: '其他上下文' },
    budget: t => t === 'chatgpt' ? 'ChatGPT Custom Instructions 建议上限' : '推荐长度配额',
  },
  en: {
    backup: 'Backup JSON', dark: 'Dark', light: 'Light',
    leftTitle: 'Personal AI memory', leftSub: 'Paste bullet points from ChatGPT, Claude, or Gemini to categorize and deduplicate locally.',
    ph: '- I am a Python developer building local-first tools.\n- Keep answers concise with runnable code examples.\n- Never write large files to C: drive.',
    addBtn: 'Add memories', searchPh: 'Filter memories by keyword...', count: n => `${n} memories`,
    rightTitle: 'Provider export', rightSub: 'Tailored output ready to paste directly into each platform.',
    copy: 'Copy', dl: 'Download', edit: 'Edit', remove: 'Remove', empty: 'No memories in this category yet.',
    editPrompt: 'Edit memory:', copied: 'Copied to clipboard ✓', removed: 'Removed', updated: 'Updated',
    added: n => `Added ${n} memories`,
    cats: { all: 'All', profile: 'Profile', style: 'Style', workflow: 'Workflow', constraints: 'Constraints', context: 'Context' },
    budget: t => t === 'chatgpt' ? 'ChatGPT Custom Instructions budget' : 'Recommended character budget',
  }
};
let lang = localStorage.getItem('amb_lang') || ((navigator.language || '').toLowerCase().startsWith('zh') ? 'zh' : 'en');
let activeCat = 'all', activeTarget = 'chatgpt', allItems = [];
function t(k){ return I18N[lang][k]; }
function esc(s){ return String(s||'').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function toast(m){ const el=document.getElementById('toast'); el.textContent=m; el.classList.add('show'); setTimeout(()=>el.classList.remove('show'),2000); }

function applyLang() {
  document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
  document.getElementById('langBtn').textContent = lang === 'zh' ? 'EN' : '中文';
  document.getElementById('backupBtn').textContent = t('backup');
  document.getElementById('themeBtn').textContent = document.documentElement.dataset.theme === 'light' ? t('dark') : t('light');
  document.getElementById('leftTitle').textContent = t('leftTitle');
  document.getElementById('leftSub').textContent = t('leftSub');
  document.getElementById('inputText').placeholder = t('ph');
  document.getElementById('importBtn').textContent = t('addBtn');
  document.getElementById('searchBox').placeholder = t('searchPh');
  document.getElementById('rightTitle').textContent = t('rightTitle');
  document.getElementById('rightSub').textContent = t('rightSub');
  document.getElementById('copyBtn').textContent = t('copy');
  document.getElementById('dlBtn').textContent = t('dl');
  const cats = t('cats');
  document.getElementById('catTabs').innerHTML = Object.entries(cats).map(([k, lbl]) =>
    `<button class="tab ${k===activeCat?'active':''}" onclick="setCat('${k}')">${esc(lbl)}</button>`).join('');
}

function setCat(c) { activeCat = c; applyLang(); renderList(); }

function renderList() {
  const q = document.getElementById('searchBox').value.trim().toLowerCase();
  const filtered = allItems.filter(i => (activeCat === 'all' || i.category === activeCat) && (!q || i.text.toLowerCase().includes(q)));
  const cats = t('cats');
  document.getElementById('totalCount').textContent = I18N[lang].count(allItems.length);
  document.getElementById('memList').innerHTML = filtered.map(i => `
    <div class="mem-item">
      <div class="mem-left">
        <div class="mem-top">
          <select class="cat-sel" onchange="updateItem('${esc(i.id)}', this.value, null)">
            ${['profile','style','workflow','constraints','context'].map(c =>
              `<option value="${c}" ${i.category===c?'selected':''}>${esc(cats[c])}</option>`).join('')}
          </select>
        </div>
        <div class="mem-text">${esc(i.text)}</div>
      </div>
      <div class="mem-actions">
        <button class="mini-btn" onclick="editItem('${esc(i.id)}', '${encodeURIComponent(i.text)}')">${t('edit')}</button>
        <button class="mini-btn del" onclick="delItem('${esc(i.id)}')">${t('remove')}</button>
      </div>
    </div>`).join('') || `<div class="sub" style="padding:18px 0">${t('empty')}</div>`;
}

async function refresh() {
  applyLang();
  allItems = await (await fetch('/api/memories')).json();
  renderList();
  const txt = await (await fetch(`/api/export?target=${activeTarget}`)).text();
  document.getElementById('exportPreview').textContent = txt;
  const dl = document.getElementById('dlBtn');
  dl.href = `/api/export?target=${activeTarget}`;
  dl.download = `${activeTarget}-memory.txt`;
  const limit = activeTarget === 'chatgpt' ? 1500 : 4000;
  const pct = Math.min(100, Math.round((txt.length / limit) * 100));
  document.getElementById('meterLabel').textContent = I18N[lang].budget(activeTarget);
  document.getElementById('charCount').textContent = `${txt.length} / ${limit}`;
  const fill = document.getElementById('meterFill');
  fill.style.width = `${pct}%`;
  fill.classList.toggle('warn', txt.length > limit);
}

async function updateItem(id, category, text) {
  await fetch(`/api/update?id=${encodeURIComponent(id)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ category, text }),
  });
  toast(t('updated'));
  refresh();
}
function editItem(id, encText) {
  const next = prompt(t('editPrompt'), decodeURIComponent(encText));
  if (next && next.trim()) updateItem(id, null, next.trim());
}
async function delItem(id) {
  await fetch(`/api/delete?id=${encodeURIComponent(id)}`, { method: 'POST' });
  toast(t('removed'));
  refresh();
}
document.getElementById('importBtn').addEventListener('click', async () => {
  const txt = document.getElementById('inputText').value.trim();
  if (!txt) return;
  const r = await (await fetch('/api/import', { method: 'POST', body: txt })).json();
  document.getElementById('inputText').value = '';
  toast(I18N[lang].added(r.added));
  refresh();
});
document.getElementById('searchBox').addEventListener('input', renderList);
document.getElementById('copyBtn').addEventListener('click', async () => {
  await navigator.clipboard.writeText(document.getElementById('exportPreview').textContent);
  toast(t('copied'));
});
document.querySelectorAll('#targetTabs .tab').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('#targetTabs .tab').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); activeTarget = b.dataset.t; refresh();
}));
document.getElementById('langBtn').addEventListener('click', () => {
  lang = lang === 'zh' ? 'en' : 'zh';
  localStorage.setItem('amb_lang', lang);
  refresh();
});
document.getElementById('themeBtn').addEventListener('click', () => {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light';
  applyLang();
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
            elif parsed.path == "/logo.jpg":
                logo_file = Path(__file__).with_name("logo.jpg")
                if logo_file.exists():
                    self._send(200, logo_file.read_bytes(), "image/jpeg")
                else:
                    self._send(404, b"", "text/plain")
            elif parsed.path == "/api/memories":
                items = [
                    {"id": m.id, "category": m.category, "text": m.text, "source": m.source}
                    for m in load_store(store_path)
                ]
                self._send(200, json.dumps(items, ensure_ascii=False).encode("utf-8"), "application/json")
            elif parsed.path == "/api/backup":
                raw = store_path.read_bytes() if store_path.exists() else b'{"schema_version":1,"memories":[]}\n'
                self._send(200, raw, "application/json")
            elif parsed.path == "/api/export":
                target = qs.get("target", ["chatgpt"])[0]
                valid = ("chatgpt", "claude", "gemini", "deepseek", "grok", "kimi", "qwen", "perplexity", "cursor", "codex")
                if target not in valid:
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
            elif parsed.path == "/api/update":
                mid = qs.get("id", [""])[0]
                length = int(self.headers.get("Content-Length", "0") or "0")
                payload = json.loads(self.rfile.read(length).decode("utf-8", errors="ignore") or "{}")
                items = load_store(store_path)
                for m in items:
                    if m.id == mid:
                        if payload.get("category") in ("profile", "style", "workflow", "constraints", "context"):
                            m.category = payload["category"]
                        if isinstance(payload.get("text"), str) and payload["text"].strip():
                            m.text = payload["text"].strip()
                save_store(store_path, items)
                self._send(200, b'{"ok":true}', "application/json")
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
