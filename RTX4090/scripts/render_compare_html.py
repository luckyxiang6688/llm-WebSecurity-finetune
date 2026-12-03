"""把多模型对照 JSONL 渲染成单文件 HTML（同一问题，多列并排）。

用法：
  render_compare_html.py --input compare_15.jsonl --out compare_15.html \
    --columns "base=Qwen3-4B 基座,tuned=4B 微调"

JSONL 每行需要：
  id, type, question, <key>_output, <key>_answer
"""
import argparse, json
from pathlib import Path

HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>多模型对照</title>
<style>
  :root {
    color-scheme: light;
    --plane:#f6f6f7; --surface:#fff; --ink:#191919; --ink2:#666;
    --grid:#e7e7e7; --border:rgba(11,11,11,.10);
    --c1:#257de0; --c2:#f47230; --c3:#00a888; --c4:#6a4ce2;
  }
  @media (prefers-color-scheme: dark) {
    :root:where(:not([data-theme="light"])) {
      color-scheme: dark;
      --plane:#0b0b0b; --surface:#191919; --ink:#efefef; --ink2:#9c9c9c;
      --grid:#303030; --border:rgba(255,255,255,.10);
      --c1:#338ced; --c2:#e76624; --c3:#00a888; --c4:#9887ef;
    }
  }
  :root[data-theme="dark"] {
    color-scheme: dark;
    --plane:#0b0b0b; --surface:#191919; --ink:#efefef; --ink2:#9c9c9c;
    --grid:#303030; --border:rgba(255,255,255,.10);
    --c1:#338ced; --c2:#e76624; --c3:#00a888; --c4:#9887ef;
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--plane); color:var(--ink);
    font-family:system-ui,-apple-system,"Segoe UI",sans-serif; -webkit-font-smoothing:antialiased; }
  .app { display:flex; min-height:100vh; }
  aside { width:300px; flex:none; border-right:1px solid var(--border);
    background:var(--surface); display:flex; flex-direction:column; height:100vh; position:sticky; top:0; }
  .brand { padding:18px 18px 10px; }
  .brand h1 { font-size:16px; margin:0 0 4px; font-weight:650; }
  .brand p { margin:0; color:var(--ink2); font-size:11px; line-height:1.5; }
  .search { margin:10px 14px; }
  .search input { width:100%; padding:8px 10px; border-radius:8px; border:1px solid var(--border);
    background:var(--plane); color:var(--ink); font-size:13px; outline:none; }
  .search input:focus { border-color:var(--c1); }
  .filters { display:flex; gap:6px; padding:0 14px 8px; }
  .filters button { flex:1; font-size:11px; padding:5px 0; border-radius:7px; border:1px solid var(--border);
    background:transparent; color:var(--ink2); cursor:pointer; }
  .filters button.on { background:var(--ink); color:var(--surface); border-color:var(--ink); }
  .list { overflow:auto; flex:1; padding:4px 10px 16px; }
  .item { padding:9px 10px; border-radius:8px; cursor:pointer; margin-bottom:4px; }
  .item:hover { background:var(--plane); }
  .item.on { background:rgba(37,125,224,.10); }
  .item .meta { display:flex; gap:6px; align-items:center; margin-bottom:3px; color:var(--ink2); font-size:10px; }
  .item .q { font-size:12px; line-height:1.45; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
  .tag { font-size:9px; padding:1px 5px; border-radius:4px; border:1px solid var(--border); color:var(--ink2); }
  main { flex:1; min-width:0; padding:22px 26px 40px; }
  .top { display:flex; align-items:flex-start; justify-content:space-between; gap:16px; margin-bottom:6px; }
  .top h2 { font-size:20px; margin:0 0 6px; font-weight:650; }
  .top p { margin:0; color:var(--ink2); font-size:12px; line-height:1.6; }
  .tools { display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
  .tools button, .tools label { font-size:11px; padding:6px 10px; border-radius:7px; border:1px solid var(--border);
    background:var(--surface); color:var(--ink); cursor:pointer; }
  .tools label { display:flex; gap:5px; align-items:center; }
  .question { margin:18px 0 14px; padding:16px 18px; background:var(--surface); border:1px solid var(--border); border-radius:12px; }
  .question .meta { color:var(--ink2); font-size:11px; margin-bottom:6px; display:flex; gap:8px; }
  .question .q { font-size:15px; line-height:1.65; font-weight:550; }
  .columns { display:grid; grid-template-columns:repeat(auto-fit,minmax(340px,1fr)); gap:16px; align-items:start; }
  .columns.stacked { grid-template-columns:1fr; }
  .col { background:var(--surface); border:1px solid var(--border); border-radius:12px; overflow:hidden; display:flex; flex-direction:column; }
  .col-head { padding:12px 14px 8px; border-top:3px solid var(--accent); display:flex; align-items:center; gap:8px; }
  .col-head h3 { font-size:13px; margin:0; font-weight:600; }
  .col-head .badges { margin-left:auto; display:flex; gap:6px; }
  .badge { font-size:10px; padding:2px 6px; border-radius:5px; background:var(--plane); color:var(--ink2); }
  .badge.warn { color:#b45309; background:rgba(180,83,9,.10); }
  .tabs { display:flex; gap:4px; padding:0 12px 8px; }
  .tabs button { font-size:11px; padding:5px 9px; border-radius:6px; border:1px solid transparent; background:transparent; color:var(--ink2); cursor:pointer; }
  .tabs button.on { border-color:var(--border); background:var(--plane); color:var(--ink); }
  .tabs .copy { margin-left:auto; }
  .content { padding:4px 16px 16px; overflow:auto; max-height:56vh; font-size:13px; line-height:1.7; white-space:pre-wrap; word-break:break-word; }
  .content pre { margin:0; white-space:pre-wrap; font-family:inherit; }
  .think { margin:0 0 12px; border:1px solid var(--grid); border-radius:8px; background:var(--plane); }
  .think summary { cursor:pointer; padding:8px 10px; font-size:11px; color:var(--ink2); }
  .think div { padding:0 10px 10px; color:var(--ink2); font-size:12px; white-space:pre-wrap; max-height:26vh; overflow:auto; }
  .empty { color:var(--ink2); font-size:12px; padding:20px; text-align:center; }
  .toast { position:fixed; left:50%; bottom:28px; transform:translateX(-50%); background:var(--ink); color:var(--surface);
    font-size:12px; padding:8px 14px; border-radius:999px; opacity:0; pointer-events:none; transition:opacity .15s; }
  .toast.on { opacity:1; }
  @media (max-width:760px) {
    .app { display:block; }
    aside { width:auto; height:auto; position:static; border-right:none; border-bottom:1px solid var(--border); }
    .list { max-height:220px; }
    main { padding:16px; }
  }
</style>
</head>
<body>
<div class="app">
  <aside>
    <div class="brand">
      <h1>多模型对照</h1>
      <p id="subtitle"></p>
    </div>
    <div class="search"><input id="search" placeholder="搜索问题 / id / 关键词"></div>
    <div class="filters">
      <button data-type="all" class="on">全部</button>
      <button data-type="domain">领域</button>
      <button data-type="general">通用</button>
    </div>
    <div class="list" id="list"></div>
  </aside>
  <main>
    <div class="top">
      <div>
        <h2 id="title">Qwen3-4B · 基座 vs 微调</h2>
        <p id="stats"></p>
      </div>
      <div class="tools">
        <label><input type="checkbox" id="thinkToggle"> 展开思考</label>
        <button id="layout">上下排列</button>
        <button id="theme">深色</button>
      </div>
    </div>
    <div class="question" id="question"></div>
    <div class="columns" id="columns"></div>
  </main>
</div>
<div class="toast" id="toast"></div>
<script>
const DATA = __DATA__;
const COLORS = ["--c1", "--c2", "--c3", "--c4"];

const state = {
  q: "", type: "all", current: DATA.rows[0] ? DATA.rows[0].id : null,
  stacked: false, openThink: false, tabs: {}
};

const $ = (id) => document.getElementById(id);
const esc = (s) => (s == null ? "" : String(s));

function parseThink(raw) {
  const m = String(raw || "").match(/<think>([\s\S]*?)<\/think>/);
  if (m) return { think: m[1].trim(), answer: String(raw).slice(m.index + m[0].length).trim(), closed: true };
  return { think: "", answer: String(raw || "").trim(), closed: false };
}

function filtered() {
  const q = state.q.trim().toLowerCase();
  return DATA.rows.filter((r) => {
    if (state.type !== "all" && r.type !== state.type) return false;
    if (!q) return true;
    return (r.id + " " + r.question + " " + r.type).toLowerCase().includes(q);
  });
}

function renderList() {
  const list = $("list");
  list.replaceChildren();
  const rows = filtered();
  if (!rows.length) {
    const d = document.createElement("div"); d.className = "empty"; d.textContent = "没有匹配的问题"; list.appendChild(d); return;
  }
  if (!rows.some((r) => r.id === state.current)) state.current = rows[0].id;
  for (const r of rows) {
    const item = document.createElement("div");
    item.className = "item" + (r.id === state.current ? " on" : "");
    item.onclick = () => { state.current = r.id; renderList(); renderMain(); };
    const meta = document.createElement("div"); meta.className = "meta";
    const id = document.createElement("span"); id.textContent = r.id;
    const tag = document.createElement("span"); tag.className = "tag";
    tag.textContent = r.type === "domain" ? "领域" : "通用";
    meta.append(id, tag);
    const q = document.createElement("div"); q.className = "q"; q.textContent = r.question;
    item.append(meta, q);
    list.appendChild(item);
  }
}

function currentRow() {
  return DATA.rows.find((r) => r.id === state.current) || DATA.rows[0];
}

function renderMain() {
  const r = currentRow();
  if (!r) return;
  const q = $("question");
  q.replaceChildren();
  const meta = document.createElement("div"); meta.className = "meta";
  const id = document.createElement("span"); id.textContent = r.id;
  const tag = document.createElement("span"); tag.className = "tag"; tag.textContent = r.type === "domain" ? "领域" : "通用";
  meta.append(id, tag);
  const qt = document.createElement("div"); qt.className = "q"; qt.textContent = r.question;
  q.append(meta, qt);

  const cols = $("columns");
  cols.className = "columns" + (state.stacked ? " stacked" : "");
  cols.replaceChildren();

  DATA.columns.forEach((col, idx) => {
    const out = r.outputs[col.key] || {};
    const raw = esc(out.raw), answer = esc(out.answer);
    const parsed = parseThink(raw);
    const tab = state.tabs[col.key] || "answer";

    const card = document.createElement("section"); card.className = "col";
    card.style.setProperty("--accent", `var(${COLORS[idx % COLORS.length]})`);

    const head = document.createElement("div"); head.className = "col-head";
    const h3 = document.createElement("h3"); h3.textContent = col.name;
    const badges = document.createElement("div"); badges.className = "badges";
    const b1 = document.createElement("span"); b1.className = "badge"; b1.textContent = `${raw.length} 字`;
    badges.appendChild(b1);
    if (!parsed.closed) { const b2 = document.createElement("span"); b2.className = "badge warn"; b2.textContent = "未闭合"; badges.appendChild(b2); }
    head.append(h3, badges);

    const tabs = document.createElement("div"); tabs.className = "tabs";
    for (const [key, label] of [["answer", "最终回答"], ["full", "完整输出"]]) {
      const btn = document.createElement("button");
      btn.textContent = label; btn.className = tab === key ? "on" : "";
      btn.onclick = () => { state.tabs[col.key] = key; renderMain(); };
      tabs.appendChild(btn);
    }
    const copy = document.createElement("button"); copy.className = "copy"; copy.textContent = "复制";
    copy.onclick = async () => {
      const text = tab === "answer" ? answer : raw;
      try { await navigator.clipboard.writeText(text); } catch (e) {
        const ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove();
      }
      toast("已复制");
    };
    tabs.appendChild(copy);

    const content = document.createElement("div"); content.className = "content";
    if (tab === "answer") {
      const pre = document.createElement("pre"); pre.textContent = answer || "（没有最终回答）"; content.appendChild(pre);
    } else if (parsed.think) {
      const det = document.createElement("details"); det.className = "think"; det.open = state.openThink;
      const sum = document.createElement("summary"); sum.textContent = `思考过程 · ${parsed.think.length} 字`;
      const div = document.createElement("div"); div.textContent = parsed.think;
      det.append(sum, div);
      const pre = document.createElement("pre"); pre.textContent = parsed.answer;
      content.append(det, pre);
    } else {
      const pre = document.createElement("pre"); pre.textContent = raw || "（无输出）"; content.appendChild(pre);
    }

    card.append(head, tabs, content);
    cols.appendChild(card);
  });
}

function toast(msg) {
  const t = $("toast"); t.textContent = msg; t.classList.add("on");
  clearTimeout(toast._t); toast._t = setTimeout(() => t.classList.remove("on"), 1200);
}

function init() {
  $("subtitle").textContent = `${DATA.rows.length} 题 · ${DATA.columns.map((c) => c.name).join(" / ")}`;
  $("title").textContent = DATA.title || "多模型对照";
  $("stats").textContent = DATA.stats || "";
  $("search").addEventListener("input", (e) => { state.q = e.target.value; renderList(); });
  document.querySelectorAll(".filters button").forEach((b) => {
    b.onclick = () => {
      state.type = b.dataset.type;
      document.querySelectorAll(".filters button").forEach((x) => x.classList.toggle("on", x === b));
      renderList(); renderMain();
    };
  });
  $("thinkToggle").addEventListener("change", (e) => { state.openThink = e.target.checked; renderMain(); });
  $("layout").addEventListener("click", () => {
    state.stacked = !state.stacked;
    $("layout").textContent = state.stacked ? "并排排列" : "上下排列";
    renderMain();
  });
  const root = document.documentElement;
  const isDark = () => (root.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")) === "dark";
  $("theme").textContent = isDark() ? "浅色" : "深色";
  $("theme").onclick = () => {
    root.dataset.theme = isDark() ? "light" : "dark";
    $("theme").textContent = isDark() ? "浅色" : "深色";
  };
  document.addEventListener("keydown", (e) => {
    if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    const rows = filtered(); if (!rows.length) return;
    const i = Math.max(0, rows.findIndex((r) => r.id === state.current));
    const j = e.key === "ArrowDown" ? Math.min(rows.length - 1, i + 1) : Math.max(0, i - 1);
    state.current = rows[j].id; renderList(); renderMain();
  });
  renderList(); renderMain();
}
init();
</script>
</body>
</html>
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="Qwen3-4B · 基座 vs 微调")
    ap.add_argument("--columns", default="base=Qwen3-4B 基座,tuned=4B 微调")
    args = ap.parse_args()

    columns = []
    for part in args.columns.split(","):
        key, name = part.split("=", 1)
        columns.append({"key": key.strip(), "name": name.strip()})

    rows = []
    for line in open(args.input, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        outputs = {}
        for c in columns:
            outputs[c["key"]] = {
                "raw": r.get(f"{c['key']}_output", ""),
                "answer": r.get(f"{c['key']}_answer", ""),
            }
        rows.append({"id": r["id"], "type": r["type"], "question": r["question"], "outputs": outputs})

    avg = []
    for c in columns:
        n = sum(len(r["outputs"][c["key"]]["raw"]) for r in rows)
        avg.append(f"{c['name']} 平均 {n // max(1, len(rows))} 字")
    stats = f"{len(rows)} 题 · " + " / ".join(avg)

    data = {"title": args.title, "columns": columns, "rows": rows, "stats": stats}
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    html = HTML.replace("__DATA__", payload)
    Path(args.out).write_text(html, encoding="utf-8")
    print(f"{args.out}: {len(rows)} 行 / {len(columns)} 个模型列")

if __name__ == "__main__":
    main()
