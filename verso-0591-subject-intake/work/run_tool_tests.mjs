// runs work/test_tools.html in headless Chrome via CDP (real time, so PBKDF2 can finish); needs the report folder served on :8765
import { spawn } from "node:child_process";
const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--disable-gpu", "--no-sandbox", "--remote-debugging-port=9333", "--user-data-dir=/tmp/chrome-cdp-test-0591", "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));
await sleep(2000);
const t = await (await fetch("http://127.0.0.1:9333/json/new?http://127.0.0.1:8765/work/test_tools.html", { method: "PUT" })).json();
const ws = new WebSocket(t.webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const pend = {};
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend[d.id]) { pend[d.id](d); delete pend[d.id]; } };
const ev = expr => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method: "Runtime.evaluate", params: { expression: expr } })); });
let txt = "";
for (let k = 0; k < 90; k++) { await sleep(1000); txt = (await ev("document.getElementById('log').textContent")).result.result.value; if (txt.includes("DONE")) break; }
console.log(txt);
ws.close(); chrome.kill();
