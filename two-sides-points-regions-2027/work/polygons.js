// node polygons.js NMAX > ../results/polygons_equal.json  -- k-gon counts of the equally spaced figure (JS engine)
// and a check against Lars Blomberg's A333025 b-file rows.
const fs = require('fs'), path = require('path');
require(path.join(__dirname, 'arrangement.js'));
const R = path.join(__dirname, '..', 'results');
const rd = (f) => fs.readFileSync(path.join(R, f), 'utf8').split('\n').filter(l => /^\d/.test(l)).map(l => l.trim().split(/\s+/).map(Number));
const a = {}; rd('b332953.txt').forEach(([k, v]) => a[k] = v);
const flat = rd('b333025.txt').map(r => r[1]); const rows = {}; let p = 0;
for (let n = 1; n <= 70 && p < flat.length; n++) { let s = 0; const row = []; while (s < a[n]) { row.push(flat[p]); s += flat[p++]; } rows[n] = row; }
const nmax = +(process.argv[2] || 40), res = {};
for (let n = 1; n <= nmax; n++) {
  const A = Arr.build(Arr.config(n, 'equal').segs);
  const h = []; A.faces.forEach(f => h[f.sides - 3] = (h[f.sides - 3] || 0) + 1);
  for (let i = 0; i < h.length; i++) h[i] = h[i] || 0;
  res[n] = { polys: h, regions: A.faces.length, matchA333025: JSON.stringify(h) === JSON.stringify(rows[n]) };
  process.stderr.write(n + ' ' + JSON.stringify(h) + ' ' + res[n].matchA333025 + '\n');
}
console.log(JSON.stringify(res));
