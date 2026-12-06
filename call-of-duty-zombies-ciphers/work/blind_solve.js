// Blind run: give blind.js each in-game ciphertext exactly as transcribed (no repairs, no recipe) and record
// which layers it finds, how many (algorithm, mode, key, IV) trials it spends, and how long it takes.
// Also runs the tracker's pre-solve transcription of The Giant #4 (three l's read as I) as a control.
// usage: node work/blind_solve.js   -> prints a summary, writes data/blind_results.js
const path = require('path'), fs = require('fs'), DIR = path.resolve(__dirname, '..');
const ZB = require(path.join(DIR, 'blind.js')); const D = require(path.join(DIR, 'data.js'));
const ids = ['tg4', 'tg4_tracker_before_solve', 'rev1', 'rev2', 'rev5', 'rev6', 'rev7', 'rev8', 'rev9', 'rev10', 'rev11', 'rev12'];
const out = {};
for (const id of ids) {
  const r = ZB.solve(D[id]);
  out[id] = { ok: r.ok, damaged: r.damaged, trials: r.trials, ms: r.ms, path: r.path.map(p => ({ op: p.op, trials: p.trials || 0, hits: p.hits || 0, modern: !!p.modern })), text: r.text.slice(0, 400) };
  console.log(id.padEnd(26), (r.ok ? (r.damaged ? 'READ (damaged spots)' : 'READ') : 'no').padEnd(21), String(r.trials).padStart(8), 'trials', String(r.ms).padStart(6), 'ms');
  for (const p of r.path) console.log('      ' + p.op + (p.modern ? '   [' + p.trials + ' trials, ' + p.hits + ' hit' + (p.hits === 1 ? '' : 's') + ']' : ''));
  console.log('      → ' + JSON.stringify(r.text.slice(0, 110)));
}
const meta = { keys: ZB.KEYS.length, algos: ZB.ALGOS, modes: ZB.MODES, window: ZB.W, pOk: ZB.P_OK, date: new Date().toISOString().slice(0, 10) };
fs.writeFileSync(path.join(DIR, 'data/blind_results.js'), '/* written by work/blind_solve.js */\n(typeof window !== "undefined" ? window : globalThis).ZBLIND_RESULTS = ' + JSON.stringify({ meta, runs: out }, null, 1) + ';\nif (typeof module !== "undefined") module.exports = (typeof window !== "undefined" ? window : globalThis).ZBLIND_RESULTS;\n');
