/* Minimal QR encoder for version-1 (21x21) symbols, byte mode, optional ECI 26 (UTF-8) header.
   Needs qr_decode.js loaded first (reuses its roleOf() and dataPath()).
   encode(text, {ecl:'L'|'M'|'Q'|'H', eci:true|false, mask:0-7|'auto'}) ->
     {ok:true, matrix, mask, ecl, penalties, codewords, binary}  or  {ok:false, reason}.
   'binary' is the matrix read row by row (dark = 1): the 441-character form the puzzle used. */
(function (root) {
  'use strict';
  const QR = root.QR || (typeof require !== 'undefined' ? require('./qr_decode.js') : null);
  const SIZE = 21;
  const ECL = { L: { bits: 1, data: 19 }, M: { bits: 0, data: 16 }, Q: { bits: 3, data: 13 }, H: { bits: 2, data: 9 } };

  const EXP = new Array(512).fill(0), LOG = new Array(256).fill(0);
  (function () {
    let x = 1;
    for (let i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 0x100) x ^= 0x11D; }
    for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
  })();
  const gmul = (a, b) => (a === 0 || b === 0) ? 0 : EXP[LOG[a] + LOG[b]];

  function rsGenerator(n) {                 // prod (x - a^i), highest degree first
    let g = [1];
    for (let i = 0; i < n; i++) {
      const next = new Array(g.length + 1).fill(0);
      for (let j = 0; j < g.length; j++) { next[j] ^= g[j]; next[j + 1] ^= gmul(g[j], EXP[i]); }
      g = next;
    }
    return g;
  }
  function rsRemainder(data, n) {
    const g = rsGenerator(n), r = data.concat(new Array(n).fill(0));
    for (let i = 0; i < data.length; i++) {
      const c = r[i];
      if (c) for (let j = 0; j < g.length; j++) r[i + j] ^= gmul(g[j], c);
    }
    return r.slice(data.length);
  }

  function bchFormat(d5) {
    let rem = d5;
    for (let i = 0; i < 10; i++) rem = (rem << 1) ^ ((rem >> 9) * 0x537);
    return ((d5 << 10) | rem) ^ 0x5412;
  }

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

  function dataCodewords(text, ecl, eci) {
    const bytes = Array.from(new TextEncoder().encode(text));
    const cap = ECL[ecl].data * 8;
    let bits = '';
    if (eci) bits += '0111' + (26).toString(2).padStart(8, '0');
    bits += '0100' + bytes.length.toString(2).padStart(8, '0');
    for (const b of bytes) bits += b.toString(2).padStart(8, '0');
    if (bits.length > cap) return null;
    bits += '0'.repeat(Math.min(4, cap - bits.length));
    while (bits.length % 8) bits += '0';
    const cw = [];
    for (let i = 0; i < bits.length; i += 8) cw.push(parseInt(bits.slice(i, i + 8), 2));
    for (let k = 0; cw.length < ECL[ecl].data; k++) cw.push(k % 2 ? 0x11 : 0xEC);
    return cw;
  }

  function functionModules(M) {
    const finder = (y0, x0) => {
      for (let y = 0; y < 7; y++) for (let x = 0; x < 7; x++) {
        const ring = Math.max(Math.abs(y - 3), Math.abs(x - 3));
        M[y0 + y][x0 + x] = ring === 2 ? 0 : 1;
      }
    };
    finder(0, 0); finder(0, 14); finder(14, 0);
    for (let i = 8; i <= 12; i++) { M[6][i] = i % 2 === 0 ? 1 : 0; M[i][6] = i % 2 === 0 ? 1 : 0; }
    M[13][8] = 1;                           // dark module
  }

  function placeFormat(M, ecl, mask) {
    const f = bchFormat((ECL[ecl].bits << 3) | mask), bit = i => (f >> i) & 1;
    for (let i = 0; i < 6; i++) M[i][8] = bit(i);
    M[7][8] = bit(6); M[8][8] = bit(7); M[8][7] = bit(8);
    for (let i = 9; i < 15; i++) M[8][14 - i] = bit(i);
    for (let i = 0; i < 8; i++) M[8][SIZE - 1 - i] = bit(i);
    for (let i = 8; i < 15; i++) M[SIZE - 15 + i][8] = bit(i);
  }

  function penalty(M) {                    // ISO 18004 rules N1..N4
    let p = 0;
    const lines = [];
    for (let i = 0; i < SIZE; i++) { lines.push(M[i]); lines.push(M.map(r => r[i])); }
    for (const L of lines) {
      let run = 1;
      for (let i = 1; i <= SIZE; i++) {
        if (i < SIZE && L[i] === L[i - 1]) run++;
        else { if (run >= 5) p += run - 2; run = 1; }
      }
      const s = L.join('');
      for (const pat of ['10111010000', '00001011101']) {
        let k = s.indexOf(pat);
        while (k !== -1) { p += 40; k = s.indexOf(pat, k + 1); }
      }
    }
    for (let y = 0; y < SIZE - 1; y++) for (let x = 0; x < SIZE - 1; x++) {
      const v = M[y][x];
      if (M[y][x + 1] === v && M[y + 1][x] === v && M[y + 1][x + 1] === v) p += 3;
    }
    const dark = M.flat().reduce((a, b) => a + b, 0), pct = dark * 100 / (SIZE * SIZE);
    p += Math.floor(Math.abs(pct - 50) / 5) * 10;
    return p;
  }

  function build(cw, ecl, mask) {
    const M = Array.from({ length: SIZE }, () => new Array(SIZE).fill(0));
    functionModules(M);
    const bits = cw.map(c => c.toString(2).padStart(8, '0')).join('');
    QR.dataPath().forEach(([y, x], i) => { M[y][x] = (+bits[i] || 0) ^ (MASKS[mask](y, x) ? 1 : 0); });
    placeFormat(M, ecl, mask);
    return M;
  }

  function encode(text, opts) {
    const o = Object.assign({ ecl: 'L', eci: true, mask: 'auto' }, opts || {});
    const data = dataCodewords(text, o.ecl, o.eci);
    if (!data) return { ok: false, reason: 'too long for a version-1 code at ECC ' + o.ecl + ' (max ' + (ECL[o.ecl].data - (o.eci ? 3 : 2)) + ' bytes)' };
    const cw = data.concat(rsRemainder(data, 26 - data.length));
    const penalties = [];
    for (let m = 0; m < 8; m++) penalties.push(penalty(build(cw, o.ecl, m)));
    const mask = o.mask === 'auto' ? penalties.indexOf(Math.min(...penalties)) : +o.mask;
    const M = build(cw, o.ecl, mask);
    return { ok: true, matrix: M, mask, ecl: o.ecl, penalties, codewords: cw, binary: M.map(r => r.join('')).join('') };
  }

  const api = { encode, penalty };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.QREnc = api;
})(typeof window !== 'undefined' ? window : globalThis);
