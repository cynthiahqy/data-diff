import base64, json
m = json.load(open("manifest.json"))
t = json.load(open("tables.json"))
for k in m:
    m[k]["tables"] = t[k]
for v in m.values():
    for s in v["shots"]:
        s["img"] = "data:image/png;base64," + base64.b64encode(open("shots/" + s["file"], "rb").read()).decode()
        del s["file"]
data = json.dumps(m)
html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>data-diff UI gallery</title>
<style>
:root{--bg:#fff;--fg:#1d1d1f;--mut:#6b6b70;--line:#d9d9de;--card:#f6f6f8;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#18181b;--fg:#ececef;--mut:#9a9aa2;--line:#3a3a40;--card:#222226;color-scheme:dark}}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,sans-serif}
header{padding:.8rem 1rem;border-bottom:1px solid var(--line);display:flex;gap:1rem;align-items:center;flex-wrap:wrap;position:sticky;top:0;background:var(--bg);z-index:5}
header h1{font-size:1.05rem;margin:0}
label{color:var(--mut)}
.panes{display:grid;grid-template-columns:1fr 1fr;gap:1rem;padding:1rem}
.panes.single{grid-template-columns:1fr}
@media (max-width:900px){.panes{grid-template-columns:1fr}}
.pane{min-width:0;border:1px solid var(--line);border-radius:8px;padding:.8rem;background:var(--card)}
.pane select{max-width:100%;font:inherit;padding:.25rem}
pre{background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:.6rem;overflow-x:auto;margin:.6rem 0;font-size:12.5px}
.cmd{color:var(--mut)}
.tabs{display:flex;flex-wrap:wrap;gap:.3rem;margin:.5rem 0}
.tabs button{font:inherit;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:6px;padding:.2rem .6rem;cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--fg);color:var(--bg)}
.tables{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin:.6rem 0}
.tbl{min-width:0;overflow-x:auto}
.tbl h3{font-size:.8rem;margin:0 0 .25rem;color:var(--mut);font-weight:600;text-transform:uppercase;letter-spacing:.04em}
table{border-collapse:collapse;font:12.5px ui-monospace,monospace;background:var(--bg)}
th,td{border:1px solid var(--line);padding:.15rem .45rem;text-align:left;white-space:nowrap}
th small{display:block;color:var(--mut);font-weight:400}
td.null{color:var(--mut);font-style:italic}
img{width:100%;height:auto;border:1px solid var(--line);border-radius:6px;display:block}
</style></head><body>
<header><h1>data-diff UI, case by case</h1>
<label><input type="checkbox" id="side" checked> side by side</label>
<span class="cmd">Each pane shows the text output and the UI view for the chosen sidebar entry.</span></header>
<div class="panes" id="panes"></div>
<script>
const DATA = __DATA__;
const names = Object.keys(DATA);
const panes = document.getElementById("panes");
const defaults = ["order", "basic"];
function pane(initial) {
  const el = document.createElement("section"); el.className = "pane";
  const sel = document.createElement("select");
  names.forEach(n => sel.add(new Option(n, n)));
  sel.value = initial;
  const cmd = document.createElement("pre"); cmd.className = "cmd";
  const out = document.createElement("pre");
  const tabs = document.createElement("div"); tabs.className = "tabs";
  const img = document.createElement("img");
  const tables = document.createElement("div"); tables.className = "tables";
  el.append(sel, cmd, out, tables, tabs, img);
  let view = 0;
  function render() {
    const d = DATA[sel.value];
    cmd.textContent = "$ " + d.cmd;
    out.textContent = d.text.trimEnd();
    tables.replaceChildren();
    ["old", "new"].forEach(which => {
      const t = d.tables[which];
      const box = document.createElement("div"); box.className = "tbl";
      const h = document.createElement("h3"); h.textContent = which === "old" ? "Before (old)" : "After (new)";
      const tb = document.createElement("table");
      const head = tb.createTHead().insertRow();
      t.cols.forEach((c, i) => { const th = document.createElement("th"); th.textContent = c; const sm = document.createElement("small"); sm.textContent = t.types[i]; th.append(sm); head.append(th); });
      const body = tb.createTBody();
      t.rows.forEach(r => { const tr = body.insertRow(); t.cols.forEach(c => { const td = tr.insertCell(); const v = r[c]; if (v === null || v === undefined) { td.textContent = "null"; td.className = "null"; } else td.textContent = v; }); });
      box.append(h, tb); tables.append(box);
    });
    tabs.replaceChildren();
    d.shots.forEach((s, i) => {
      const b = document.createElement("button");
      b.textContent = s.label; b.setAttribute("aria-pressed", String(i === view));
      b.onclick = () => { view = i; render(); };
      tabs.append(b);
    });
    if (view >= d.shots.length) view = 0;
    img.src = d.shots[view].img; img.alt = sel.value + ": " + d.shots[view].label;
  }
  sel.onchange = () => { view = 0; render(); };
  render();
  return el;
}
const left = pane(defaults[0]), right = pane(defaults[1]);
panes.append(left, right);
document.getElementById("side").onchange = e => {
  right.hidden = !e.target.checked; panes.classList.toggle("single", !e.target.checked);
};
</script></body></html>
""".replace("__DATA__", data.replace("</", "<\\/"))
open("index.html", "w").write(html)
print(len(html) // 1024, "KB")
