// node work/test_dotcode_js.js  -- checks dotcode.js against TEC-IT reference symbols, medallion grids and BWIPP
const path = require('path'), fs = require('fs');
const DC = require(path.join(__dirname, '..', 'dotcode.js'));
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'grids', 'tecit_reference_grids.json')));
let ok = 0, bad = 0;
for (const [s, g] of Object.entries(ref)) {
  const e = DC.encode(s);
  const same = JSON.stringify(e.grid) === JSON.stringify(g);
  const d = DC.decode(g);
  console.log(s, 'encode==TEC-IT', same, 'size', e.W + 'x' + e.H, 'mask', e.mask, 'scores', e.scores.join(','), '| decode', d.text, d.ok, d.corrected);
  same && d.text === s ? ok++ : bad++;
}
const gdir = path.join(__dirname, 'grids');
for (const f of fs.readdirSync(gdir).filter(f => f.endsWith('.json') && !f.startsWith('tecit') && !f.includes('marks'))) {
  const g = JSON.parse(fs.readFileSync(path.join(gdir, f)));
  const d = DC.decode(g);
  console.log('medallion', f.padEnd(32), d.text, d.ok ? 'ok' : 'FAIL', 'corrected', JSON.stringify(d.corrected), 'mask', d.mask);
}
// BWIPP comparison (leading FNC1 on), if bwip-js is installed
try {
  const bwipjs = require('bwip-js');
  const rnd = n => Array.from({length: n}, () => '0123456789sury'[Math.floor(Math.random() * 14)]).join('');
  const tests = ['43sy84sy', 'Hello World', '12345678', 'ABCdef123456', 'SOLUS IPSE NON', ...Array.from({length: 40}, () => rnd(8)), ...Array.from({length: 20}, () => rnd(14))];
  let same = 0;
  for (const t of tests) {
    const r = bwipjs.raw('dotcode', t, '')[0];
    const g = []; for (let y = 0; y < r.pixy; y++) { const row = []; for (let x = 0; x < r.pixx; x++) row.push(r.pixs[y * r.pixx + x] ? 1 : 0); g.push(row); }
    const e = DC.encode(t, {leadingFNC1: true});
    const eq = JSON.stringify(e.grid) === JSON.stringify(g);
    if (eq) same++; else console.log('BWIPP differs for', JSON.stringify(t), 'ours', e.W + 'x' + e.H, 'mask', e.mask, 'bwipp', r.pixx + 'x' + r.pixy, 'bwipp decodes as', DC.decode(g).text);
    if (DC.decode(g).text !== t) console.log('decode mismatch on BWIPP symbol', t, DC.decode(g).text);
  }
  console.log('BWIPP identical', same, '/', tests.length);
} catch (e) { console.log('bwip-js not available:', e.message); }
console.log('TEC-IT reference matches:', ok, 'failures:', bad);
