import { spawn, execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
// Run from anywhere: node design/ui-gallery/shoot.mjs [pair,pair,...]
// Needs target/release/data-diff, ui/dist (npm run build in ui/), and Chrome.
const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "../..");
const SP = fs.mkdtempSync(path.join(os.tmpdir(), "ui-gallery-"));  // scratch: browser profiles, no-op `open`
fs.mkdirSync(SP + "/bin"); fs.writeFileSync(SP + "/bin/open", "#!/bin/sh\nexit 0\n", { mode: 0o755 });  // stop --ui opening tabs
fs.mkdirSync(HERE + "/shots", { recursive: true });
const BIN = ROOT + "/target/release/data-diff";
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const pairs = [
 ["basic", ["--key","id"]], ["compound-key", []], ["scatter", ["--key","id"]], ["no-key", []],
 ["regenerate", []], ["fanout", ["--key","id"]], ["fanout-nokey", [], "demo", "fanout"], ["types", ["--key","id"]], ["promoted", []],
 ["temporal", []], ["order", ["--key","id"]], ["rename", ["--key","id"]],
 ["key-rename", ["--key","customer_id/id"]], ["approx-rename", ["--key","id"]],
 ["hint-rename", ["--key","id","--hint","col_rename(discount -> markdown)"]],
 ["swap", ["--key","id"]], ["swap-types", ["--key","id"]],
 ["append", [], "design/cases"], ["filter", [], "design/cases"], ["derived", [], "design/cases"],
];
const only = process.argv[2] ? process.argv[2].split(",") : null;
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const env = { ...process.env, PATH: SP + "/bin:" + process.env.PATH };
const manifest = {};
let port = 9600;
for (const [name, extra, dir = "demo", source = name] of pairs) {
  if (only && !only.includes(name)) continue;
  const old = `${dir}/${source}-old.parquet`, neu = `${dir}/${source}-new.parquet`;
  const text = execFileSync(BIN, [old, neu, ...extra], { cwd: ROOT }).toString();
  const srv = spawn(BIN, [old, neu, ...extra, "--ui", "--port", String(port)], { cwd: ROOT, env, stdio: "ignore" });
  const dbg = port + 1000;
  const ch = spawn(CHROME, ["--headless=new","--disable-gpu","--hide-scrollbars",`--remote-debugging-port=${dbg}`,`--user-data-dir=${SP}/prof-${name}`,"--window-size=1400,720","about:blank"], { stdio: "ignore" });
  let ws;
  for (let t = 0; t < 40; t++) { try { const l = await (await fetch(`http://127.0.0.1:${dbg}/json`)).json(); const pg = l.find(x => x.type === "page"); if (pg) { ws = new WebSocket(pg.webSocketDebuggerUrl); break; } } catch {} await sleep(250); }
  await new Promise(r => ws.addEventListener("open", r));
  let id = 0; const pend = new Map();
  ws.addEventListener("message", e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); } });
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await send("Emulation.setDeviceMetricsOverride", { width: 1400, height: 720, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: `http://127.0.0.1:${port}/` });
  await sleep(1800);
  const ev = async (expr) => (await send("Runtime.evaluate", { expression: expr, returnByValue: true })).result?.value;
  const labels = await ev(`[...document.querySelectorAll('nav.sidebar button')].map(b => b.innerText.replace(/\\s+/g,' ').trim())`) || [];
  const shots = [];
  for (let i = 0; i < labels.length; i++) {
    await ev(`document.querySelectorAll('nav.sidebar button')[${i}].click()`);
    await sleep(900);
    const r = await send("Page.captureScreenshot", { format: "png" });
    const file = `${name}-${i}.png`;
    fs.writeFileSync(`${HERE}/shots/${file}`, Buffer.from(r.data, "base64"));
    shots.push({ label: labels[i], file });
  }
  manifest[name] = { cmd: `data-diff ${old} ${neu} ${extra.map(a => /[ >]/.test(a) ? `'${a}'` : a).join(" ")}`.trim(), text, shots };
  ws.close(); ch.kill(); srv.kill(); await sleep(400);
  fs.rmSync(`${SP}/prof-${name}`, { recursive: true, force: true });
  port++;
}
fs.writeFileSync(`${HERE}/manifest${only ? "-partial" : ""}.json`, JSON.stringify(manifest, null, 1));
console.log(Object.entries(manifest).map(([k, v]) => k + ": " + v.shots.map(s => s.label).join(" | ")).join("\n"));
