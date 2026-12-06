/* Minimal QR decoder for version-1 (21x21) codes — JavaScript port of qr_decode.py.
   decode(M): M[y][x] truthy = dark module.  Returns {ok:true, ecl, mask, text, ...} or {ok:false, reason}.
   Only checks the Reed-Solomon syndromes (no error correction); that is enough for a clean code. */
(function (root) {
  'use strict';
  const SIZE = 21;
  const ECL_BITS = { 1: 'L', 0: 'M', 3: 'Q', 2: 'H' };
  const DATA_CW = { L: 19, M: 16, Q: 13, H: 9 };
  const ALNUM = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:';

  const EXP = new Array(512).fill(0), LOG = new Array(256).fill(0);
  (function () {
    let x = 1;
    for (let i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 0x100) x ^= 0x11D; }
    for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
  })();
  const gmul = (a, b) => (a === 0 || b === 0) ? 0 : EXP[LOG[a] + LOG[b]];
  function polyEval(p, x) { let y = 0; for (const c of p) y = gmul(y, x) ^ c; return y; }
  function syndromes(cw, n) { const s = []; for (let i = 0; i < n; i++) s.push(polyEval(cw, EXP[i])); return s; }

  const popcount = v => { let c = 0; while (v) { c += v & 1; v >>= 1; } return c; };
  function bchFormat(d5) {
    let rem = d5;
    for (let i = 0; i < 10; i++) rem = (rem << 1) ^ ((rem >> 9) * 0x537);
    return ((d5 << 10) | rem) ^ 0x5412;
  }
  const bitsToWord = bits => bits.reduce((w, b, i) => w | ((b ? 1 : 0) << i), 0);
  const wordToStr = w => { let s = ''; for (let i = 14; i >= 0; i--) s += (w >> i) & 1; return s; };

  function readFormat(M) {
    const c1 = [];
    for (let i = 0; i < 6; i++) c1.push(M[i][8]);
    c1.push(M[7][8], M[8][8], M[8][7]);
    for (let i = 9; i < 15; i++) c1.push(M[8][14 - i]);
    const c2 = [];
    for (let i = 0; i < 8; i++) c2.push(M[8][SIZE - 1 - i]);
    for (let i = 8; i < 15; i++) c2.push(M[SIZE - 15 + i][8]);
    const w1 = bitsToWord(c1), w2 = bitsToWord(c2);
    let best = null;
    for (let d = 0; d < 32; d++) {
      const f = bchFormat(d), dist = Math.min(popcount(f ^ w1), popcount(f ^ w2));
      if (best === null || dist < best.dist) best = { dist, d, word: f };
    }
    if (best.dist > 3) throw new Error('format information unreadable (best match is ' + best.dist + ' bits off)');
    return { ecl: ECL_BITS[best.d >> 3], mask: best.d & 7, dist: best.dist, data: best.d,
             copy1: wordToStr(w1), copy2: wordToStr(w2), word: wordToStr(best.word),
             d1: popcount(best.word ^ w1), d2: popcount(best.word ^ w2) };
  }

  /* role of each module of a version-1 symbol */
  function roleOf(y, x) {
    const inF = (y0, x0) => y >= y0 && y < y0 + 7 && x >= x0 && x < x0 + 7;
    if (inF(0, 0) || inF(0, 14) || inF(14, 0)) return 'finder';
    if ((y === 7 && x <= 7) || (x === 7 && y <= 7)) return 'separator';
    if ((y === 7 && x >= 13) || (x === 13 && y <= 7)) return 'separator';
    if ((y === 13 && x <= 7) || (x === 7 && y >= 13)) return 'separator';
    if (y === 6 && x >= 8 && x <= 12) return 'timing';
    if (x === 6 && y >= 8 && y <= 12) return 'timing';
    if (y === 8 && (x <= 8 || x >= 13)) return 'format';
    if (x === 8 && (y <= 8 || y >= 14)) return 'format';
    if (y === 13 && x === 8) return 'dark';
    return 'data';
  }
  const isFunction = (y, x) => roleOf(y, x) !== 'data';

  const MASKS = [
    (y, x) => (x + y) % 2 === 0,
    (y, x) => y % 2 === 0,
    (y, x) => x % 3 === 0,
    (y, x) => (x + y) % 3 === 0,
    (y, x) => (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0,
    (y, x) => (x * y) % 2 + (x * y) % 3 === 0,
    (y, x) => ((x * y) % 2 + (x * y) % 3) % 2 === 0,
    (y, x) => (((x + y) % 2) + (x * y) % 3) % 2 === 0,
  ];

  function dataPath() {
    const out = [];
    let right = SIZE - 1;
    while (right >= 1) {
      if (right === 6) right = 5;
      for (let vert = 0; vert < SIZE; vert++) {
        for (let j = 0; j < 2; j++) {
          const x = right - j, up = ((right + 1) & 2) === 0, y = up ? SIZE - 1 - vert : vert;
          if (!isFunction(y, x)) out.push([y, x]);
        }
      }
      right -= 2;
    }
    return out;
  }
  const PATH = dataPath();

  function codewords(M, mask) {
    const bits = PATH.map(([y, x]) => (M[y][x] ? 1 : 0) ^ (MASKS[mask](y, x) ? 1 : 0));
    const cw = [];
    for (let i = 0; i < bits.length; i += 8) cw.push(parseInt(bits.slice(i, i + 8).join(''), 2));
    return cw;
  }

  function parse(cwData) {
    const bits = cwData.map(c => c.toString(2).padStart(8, '0')).join('');
    let p = 0;
    const bytes = [], modes = [];
    while (p + 4 <= bits.length) {
      const mode = parseInt(bits.slice(p, p + 4), 2); p += 4;
      if (mode === 0) break;
      if (mode === 7) {                       // ECI designator, 1-byte form (26 = UTF-8)
        const eci = parseInt(bits.slice(p, p + 8), 2); p += 8;
        modes.push('ECI ' + eci);
        continue;
      }
      if (mode === 4) {
        const n = parseInt(bits.slice(p, p + 8), 2); p += 8;
        for (let i = 0; i < n; i++) { bytes.push(parseInt(bits.slice(p, p + 8), 2)); p += 8; }
        modes.push('byte');
      } else if (mode === 2) {
        const n = parseInt(bits.slice(p, p + 9), 2); p += 9;
        let s = '';
        for (let i = 0; i < Math.floor(n / 2); i++) { const v = parseInt(bits.slice(p, p + 11), 2); p += 11; s += ALNUM[Math.floor(v / 45)] + ALNUM[v % 45]; }
        if (n % 2) { s += ALNUM[parseInt(bits.slice(p, p + 6), 2)]; p += 6; }
        for (const ch of s) bytes.push(ch.charCodeAt(0));
        modes.push('alphanumeric');
      } else if (mode === 1) {
        const n = parseInt(bits.slice(p, p + 10), 2); p += 10;
        let s = '';
        for (let i = 0; i < Math.floor(n / 3); i++) { s += String(parseInt(bits.slice(p, p + 10), 2)).padStart(3, '0'); p += 10; }
        if (n % 3 === 2) { s += String(parseInt(bits.slice(p, p + 7), 2)).padStart(2, '0'); p += 7; }
        else if (n % 3 === 1) { s += String(parseInt(bits.slice(p, p + 4), 2)); p += 4; }
        for (const ch of s) bytes.push(ch.charCodeAt(0));
        modes.push('numeric');
      } else throw new Error('unsupported mode indicator ' + mode);
    }
    return { text: new TextDecoder('utf-8').decode(Uint8Array.from(bytes)), modes, bits };
  }

  function decode(M) {
    try {
      const fmt = readFormat(M);
      const cw = codewords(M, fmt.mask), nd = DATA_CW[fmt.ecl], nec = cw.length - nd;
      const bad = syndromes(cw, nec).filter(s => s !== 0).length;
      if (bad) return { ok: false, reason: 'format info reads (ECC ' + fmt.ecl + ', mask ' + fmt.mask + ') but the Reed–Solomon check fails (' + bad + ' of ' + nec + ' syndromes non-zero)', fmt };
      const p = parse(cw.slice(0, nd));
      return { ok: true, ecl: fmt.ecl, mask: fmt.mask, fmt, codewords: cw, dataCodewords: nd, ...p };
    } catch (e) { return { ok: false, reason: e.message }; }
  }

  const api = { SIZE, decode, roleOf, isFunction, dataPath: () => PATH.slice() };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.QR = api;
})(typeof window !== 'undefined' ? window : globalThis);
