// node blind_test.js : mirrors the page's blind decoder, reports byte accuracy
const fs = require('fs');
const train = fs.readFileSync(__dirname + '/train.txt', 'utf8');
const C = fs.readFileSync(__dirname + '/../ciphertext_reddit.bin');
const PB = fs.readFileSync(__dirname + '/../plaintext.txt');
let cr = Array.from(C); // undo LF doubling
for (let i = 0; i + 1 < cr.length; i++) if (cr[i] === 10 && cr[i + 1] === 10) cr.splice(i, 1);
const MASKS = [0x00,0x01,0x06,0x0E,0x18,0x1C,0x20,0x78]; for (const m of MASKS.slice()) MASKS.push(m ^ 0xFF);
const ORDER = process.argv[3] ? +process.argv[3] : 4;
const t = new TextEncoder().encode(train.replace(/\n/g, '\r\n'));
const c = [null]; for (let n = 1; n <= ORDER; n++) c.push(new Map());
for (let n = 1; n <= ORDER; n++) { const m = c[n]; for (let i = 0; i + n <= t.length; i++) { let k = 0; for (let j = 0; j < n; j++) k = k * 256 + t[i + j]; m.set(k, (m.get(k) || 0) + 1); } }
const POW = [1, 256, 65536, 16777216, 4294967296];
const cache = new Map();
function lp(st, clen, x) {
  const key = (clen * POW[ORDER - 1] + st) * 256 + x, hit = cache.get(key); if (hit !== undefined) return hit;
  let p = ((c[1].get(x) || 0) + 0.05) / (t.length + 12.8);
  for (let n = 1; n <= clen; n++) { const cx = st % POW[n], den = c[n].get(cx) || 0; if (!den) break;
    const num = c[n + 1].get(cx * 256 + x) || 0, lam = den / (den + 2); p = lam * num / den + (1 - lam) * p; }
  const r = Math.log(p); cache.set(key, r); return r;
}
const W = +process.argv[2] || 64;
let beams = [{ s: 0, st: 0, bp: -1, x: -1 }]; const hist = [];
for (let i = 0; i < cr.length; i++) {
  const nb = new Map(), cl = Math.min(i, ORDER - 1);
  const cs = cr[i] === 0x20 ? [0x20, 0x00] : [cr[i]];
  for (let bi = 0; bi < beams.length; bi++) { const b = beams[bi];
    for (const cc of cs) for (const m of MASKS) { const x = cc ^ m, sc = b.s + lp(b.st, cl, x), st = (b.st * 256 + x) % POW[ORDER - 1], e = nb.get(st);
      if (!e || e.s < sc) nb.set(st, { s: sc, st, bp: bi, x }); } }
  beams = [...nb.values()].sort((a, b) => b.s - a.s).slice(0, W); hist.push(beams);
}
const out = new Uint8Array(cr.length); let k = 0;
for (let j = cr.length - 1; j >= 0; j--) { const e = hist[j][k]; out[j] = e.x; k = e.bp; }
let ok = 0; for (let j = 0; j < out.length; j++) if (out[j] === PB[j]) ok++;
console.log('beam', W, 'order', ORDER, 'acc', ok, '/', out.length, (100 * ok / out.length).toFixed(1) + '%');
if (process.argv[4]) console.log(new TextDecoder().decode(out).replace(/\r/g, ''));
