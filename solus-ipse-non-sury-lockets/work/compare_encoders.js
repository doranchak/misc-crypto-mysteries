// Compare TEC-IT reference grids with zint-style (leading FNC1) and BWIPP encodings. NODE_PATH must reach bwip-js.
const path = require('path'), fs = require('fs');
const DC = require(path.join(__dirname, '..', 'dotcode.js'));
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'grids', 'tecit_reference_grids.json')));
const bwipjs = require('bwip-js');
const J = JSON.stringify;
let zd = 0, bd = 0;
for (const [s, g] of Object.entries(ref)) {
  const z = DC.encode(s, {leadingFNC1: true});
  const r = bwipjs.raw('dotcode', s, '')[0]; const b = [];
  for (let y = 0; y < r.pixy; y++) { const row = []; for (let x = 0; x < r.pixx; x++) row.push(r.pixs[y * r.pixx + x] ? 1 : 0); b.push(row); }
  const zs = J(z.grid) === J(g), bs = J(b) === J(g);
  if (!zs) zd++; if (!bs) bd++;
  console.log(s, 'zint-style same:', zs, z.W + 'x' + z.H, 'mask', z.mask, '| BWIPP same:', bs, r.pixx + 'x' + r.pixy, 'mask', DC.decode(b).mask);
}
console.log('zint-style differs on', zd, '/10; BWIPP differs on', bd, '/10');
for (const s of ['u9568282', 'r5u83y21']) { const r = bwipjs.raw('dotcode', s, '')[0]; const e = DC.encode(s); console.log(s, 'BWIPP', r.pixx + 'x' + r.pixy, 'zint/TEC-IT-style', e.W + 'x' + e.H); }
