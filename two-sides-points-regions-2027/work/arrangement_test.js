// node arrangement_test.js [nmax]  -- checks the JS engine against OEIS b-files and the generic formula
const fs = require('fs'), path = require('path');
require(path.join(__dirname, 'arrangement.js'));
const Arr = globalThis.Arr;
const R = path.join(__dirname, '..', 'results');
const rd = (f) => fs.readFileSync(path.join(R, f), 'utf8').split('\n').filter(l => /^\d/.test(l)).map(l => l.trim().split(/\s+/).map(Number));
const a = {}; rd('b332953.txt').forEach(([k, v]) => a[k] = v);
const ah = {}; rd('b332358.txt').forEach(([k, v]) => ah[k] = v);
// split A333025 flat b-file into rows by row sums = a(n)
const flat = rd('b333025.txt').map(r => r[1]); const rows = {}; let p = 0;
for (let n = 1; n <= 70 && p < flat.length; n++) { let s = 0; const row = []; while (s < a[n]) { row.push(flat[p]); s += flat[p++]; } rows[n] = row; }
const nmax = +(process.argv[2] || 14);
let ok = true;
for (let n = 1; n <= nmax; n++) {
  const t0 = Date.now();
  const A = Arr.build(Arr.config(n, 'equal').segs);
  const hist = []; A.faces.forEach(f => hist[f.sides - 3] = (hist[f.sides - 3] || 0) + 1);
  for (let i = 0; i < hist.length; i++) hist[i] = hist[i] || 0;
  const okA = A.faces.length === a[n] && JSON.stringify(hist) === JSON.stringify(rows[n]);
  const G = Arr.build(Arr.config(n, 'generic', 777).segs);
  const gen = n * n + (n * (n - 1) / 2) ** 2;
  const H = Arr.build(Arr.config(n, 'harmonic').segs);
  const hh = []; H.faces.forEach(f => hh[f.sides] = (hh[f.sides] || 0) + 1);
  const okG = G.faces.length === gen, okH = H.faces.length + 1 === ah[n] && Object.keys(hh).every(k => k == 3 || k == 4);
  ok = ok && okA && okG && okH;
  console.log(n, 'equal', A.faces.length, a[n], JSON.stringify(hist), okA ? 'OK' : 'BAD', '| generic', G.faces.length, gen, okG ? 'OK' : 'BAD', '| harmonic+1', H.faces.length + 1, ah[n], JSON.stringify(hh.filter(x=>x!==undefined)), okH ? 'OK' : 'BAD', (Date.now() - t0) + 'ms');
}
console.log(ok ? 'ALL OK' : 'MISMATCH');
