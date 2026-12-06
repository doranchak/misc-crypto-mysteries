/* zcrypto.js - self-contained re-implementations of every layer used by the
 * Black Ops III Zombies ciphers in this report (The Giant 4, Revelations 1-12).
 *
 * Written from the published algorithm specifications; conventions (byte
 * order, key padding, 8-bit CFB, ASCII "0" IVs) follow libmcrypt / PHP mcrypt,
 * which is what the web encryption tools of 2015-2016 used.
 *
 * Works in a browser (window.ZC) and in Node (module.exports).
 */
(function (root) {
'use strict';
const ZC = {};

/* ------------------------------------------------------------ utilities */
const enc = new TextEncoder(), dec = new TextDecoder('utf-8', { fatal: false });
ZC.utf8 = s => enc.encode(s);
ZC.str = b => dec.decode(b);
ZC.latin1 = b => { let s = ''; for (const x of b) s += String.fromCharCode(x); return s; };
ZC.fromLatin1 = s => Uint8Array.from(s, c => c.charCodeAt(0) & 255);
ZC.hex = b => Array.from(b, x => x.toString(16).padStart(2, '0')).join('');
ZC.unhex = s => { s = s.replace(/[^0-9a-fA-F]/g, ''); const o = new Uint8Array(s.length >> 1);
  for (let i = 0; i < o.length; i++) o[i] = parseInt(s.substr(2 * i, 2), 16); return o; };
const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
ZC.b64 = b => { let s = '';
  for (let i = 0; i < b.length; i += 3) {
    const n = (b[i] << 16) | ((b[i + 1] || 0) << 8) | (b[i + 2] || 0);
    s += B64[n >> 18 & 63] + B64[n >> 12 & 63] + (i + 1 < b.length ? B64[n >> 6 & 63] : '=') + (i + 2 < b.length ? B64[n & 63] : '=');
  } return s; };
ZC.unb64 = s => { s = s.replace(/[^A-Za-z0-9+/]/g, ''); const out = []; let acc = 0, bits = 0;
  for (const c of s) { acc = (acc << 6) | B64.indexOf(c); bits += 6;
    if (bits >= 8) { bits -= 8; out.push((acc >> bits) & 255); } }
  return Uint8Array.from(out); };
ZC.reverse = s => typeof s === 'string' ? Array.from(s).reverse().join('') : Uint8Array.from(s).reverse();
ZC.concat = (...a) => { const o = new Uint8Array(a.reduce((n, x) => n + x.length, 0)); let p = 0; for (const x of a) { o.set(x, p); p += x.length; } return o; };
/* PHP-mcrypt style key: raw bytes, right-padded with NUL to `size` */
ZC.key = (s, size) => { const k = typeof s === 'string' ? ZC.utf8(s) : s; if (!size) return k; const o = new Uint8Array(size); o.set(k.subarray(0, size)); return o; };
ZC.asciiIV = n => new Uint8Array(n).fill(0x30);   // "0000..." as typed into the web tools
const rotl = (x, n) => ((x << n) | (x >>> (32 - n))) >>> 0;
const rotr = (x, n) => ((x >>> n) | (x << (32 - n))) >>> 0;
const be32 = (b, i) => ((b[i] << 24) | (b[i + 1] << 16) | (b[i + 2] << 8) | b[i + 3]) >>> 0;
const le32 = (b, i) => (b[i] | (b[i + 1] << 8) | (b[i + 2] << 16) | (b[i + 3] << 24)) >>> 0;
const putBE = (b, i, v) => { b[i] = v >>> 24; b[i + 1] = v >>> 16; b[i + 2] = v >>> 8; b[i + 3] = v; };
const putLE = (b, i, v) => { b[i] = v; b[i + 1] = v >>> 8; b[i + 2] = v >>> 16; b[i + 3] = v >>> 24; };
ZC._w = { rotl, rotr, be32, le32, putBE, putLE };

/* ------------------------------------------------------------ modes
 * A block cipher object: { bs, enc(blockBytes)->bytes, dec(blockBytes)->bytes } */
ZC.ecbDecrypt = (c, data) => { const o = new Uint8Array(data.length - data.length % c.bs);
  for (let i = 0; i < o.length; i += c.bs) o.set(c.dec(data.subarray(i, i + c.bs)), i); return o; };
ZC.ecbEncrypt = (c, data) => { const n = Math.ceil(data.length / c.bs) * c.bs, p = new Uint8Array(n); p.set(data);
  const o = new Uint8Array(n); for (let i = 0; i < n; i += c.bs) o.set(c.enc(p.subarray(i, i + c.bs)), i); return o; };
/* mcrypt "cfb" = 8-bit CFB: one block encryption per byte */
ZC.cfb8Decrypt = (c, data, iv) => { const reg = Uint8Array.from(iv), o = new Uint8Array(data.length);
  for (let j = 0; j < data.length; j++) { const k = c.enc(reg)[0]; o[j] = data[j] ^ k;
    reg.copyWithin(0, 1); reg[c.bs - 1] = data[j]; } return o; };
ZC.cfb8Encrypt = (c, data, iv) => { const reg = Uint8Array.from(iv), o = new Uint8Array(data.length);
  for (let j = 0; j < data.length; j++) { const k = c.enc(reg)[0]; o[j] = data[j] ^ k;
    reg.copyWithin(0, 1); reg[c.bs - 1] = o[j]; } return o; };

/* ------------------------------------------------------------ XXTEA (Corrected Block TEA) */
ZC.xxtea = function (keyBytes, littleEndian = true) {
  const k = new Uint32Array(4), kb = ZC.key(keyBytes, 16), rd = littleEndian ? le32 : be32, wr = littleEndian ? putLE : putBE;
  for (let i = 0; i < 4; i++) k[i] = rd(kb, 4 * i);
  const D = 0x9e3779b9;
  const toW = b => { const v = new Uint32Array(b.length >> 2); for (let i = 0; i < v.length; i++) v[i] = rd(b, 4 * i); return v; };
  const toB = v => { const b = new Uint8Array(v.length * 4); for (let i = 0; i < v.length; i++) wr(b, 4 * i, v[i]); return b; };
  const MX = (sum, y, z, p, e) => ((((z >>> 5) ^ (y << 2)) + ((y >>> 3) ^ (z << 4))) ^ ((sum ^ y) + (k[(p & 3) ^ e] ^ z))) >>> 0;
  return {
    enc(b) { const v = toW(b), n = v.length; let rounds = 6 + ((52 / n) | 0), sum = 0, z = v[n - 1], y, e, p;
      while (rounds-- > 0) { sum = (sum + D) >>> 0; e = (sum >>> 2) & 3;
        for (p = 0; p < n - 1; p++) { y = v[p + 1]; z = v[p] = (v[p] + MX(sum, y, z, p, e)) >>> 0; }
        y = v[0]; z = v[n - 1] = (v[n - 1] + MX(sum, y, z, p, e)) >>> 0; }
      return toB(v); },
    dec(b) { const v = toW(b), n = v.length; let rounds = 6 + ((52 / n) | 0), sum = (rounds * D) >>> 0, y = v[0], z, e, p;
      while (rounds-- > 0) { e = (sum >>> 2) & 3;
        for (p = n - 1; p > 0; p--) { z = v[p - 1]; y = v[p] = (v[p] - MX(sum, y, z, p, e)) >>> 0; }
        z = v[n - 1]; y = v[0] = (v[0] - MX(sum, y, z, p, e)) >>> 0; sum = (sum - D) >>> 0; }
      return toB(v); } };
};

/* ------------------------------------------------------------ XTEA (mcrypt: big-endian, 32 cycles) */
ZC.XTEA = function (keyBytes) {
  const kb = ZC.key(keyBytes, 16), k = [0, 1, 2, 3].map(i => be32(kb, 4 * i)), D = 0x9e3779b9;
  return { bs: 8,
    enc(b) { let y = be32(b, 0), z = be32(b, 4), sum = 0;
      for (let i = 0; i < 32; i++) { y = (y + ((((z << 4) ^ (z >>> 5)) + z) ^ (sum + k[sum & 3]))) >>> 0;
        sum = (sum + D) >>> 0; z = (z + ((((y << 4) ^ (y >>> 5)) + y) ^ (sum + k[(sum >>> 11) & 3]))) >>> 0; }
      const o = new Uint8Array(8); putBE(o, 0, y); putBE(o, 4, z); return o; },
    dec(b) { let y = be32(b, 0), z = be32(b, 4), sum = (D * 32) >>> 0;
      for (let i = 0; i < 32; i++) { z = (z - ((((y << 4) ^ (y >>> 5)) + y) ^ (sum + k[(sum >>> 11) & 3]))) >>> 0;
        sum = (sum - D) >>> 0; y = (y - ((((z << 4) ^ (z >>> 5)) + z) ^ (sum + k[sum & 3]))) >>> 0; }
      const o = new Uint8Array(8); putBE(o, 0, y); putBE(o, 4, z); return o; } };
};

/* ------------------------------------------------------------ DES */
(function () {
  const IP = [58,50,42,34,26,18,10,2,60,52,44,36,28,20,12,4,62,54,46,38,30,22,14,6,64,56,48,40,32,24,16,8,
              57,49,41,33,25,17,9,1,59,51,43,35,27,19,11,3,61,53,45,37,29,21,13,5,63,55,47,39,31,23,15,7];
  const FP = new Array(64); IP.forEach((v, i) => { FP[v - 1] = i + 1; });
  const E = [32,1,2,3,4,5,4,5,6,7,8,9,8,9,10,11,12,13,12,13,14,15,16,17,16,17,18,19,20,21,20,21,22,23,24,25,24,25,26,27,28,29,28,29,30,31,32,1];
  const P = [16,7,20,21,29,12,28,17,1,15,23,26,5,18,31,10,2,8,24,14,32,27,3,9,19,13,30,6,22,11,4,25];
  const PC1 = [57,49,41,33,25,17,9,1,58,50,42,34,26,18,10,2,59,51,43,35,27,19,11,3,60,52,44,36,
               63,55,47,39,31,23,15,7,62,54,46,38,30,22,14,6,61,53,45,37,29,21,13,5,28,20,12,4];
  const PC2 = [14,17,11,24,1,5,3,28,15,6,21,10,23,19,12,4,26,8,16,7,27,20,13,2,41,52,31,37,47,55,30,40,51,45,33,48,44,49,39,56,34,53,46,42,50,36,29,32];
  const SH = [1,1,2,2,2,2,2,2,1,2,2,2,2,2,2,1];
  const S = [
   [14,4,13,1,2,15,11,8,3,10,6,12,5,9,0,7,0,15,7,4,14,2,13,1,10,6,12,11,9,5,3,8,4,1,14,8,13,6,2,11,15,12,9,7,3,10,5,0,15,12,8,2,4,9,1,7,5,11,3,14,10,0,6,13],
   [15,1,8,14,6,11,3,4,9,7,2,13,12,0,5,10,3,13,4,7,15,2,8,14,12,0,1,10,6,9,11,5,0,14,7,11,10,4,13,1,5,8,12,6,9,3,2,15,13,8,10,1,3,15,4,2,11,6,7,12,0,5,14,9],
   [10,0,9,14,6,3,15,5,1,13,12,7,11,4,2,8,13,7,0,9,3,4,6,10,2,8,5,14,12,11,15,1,13,6,4,9,8,15,3,0,11,1,2,12,5,10,14,7,1,10,13,0,6,9,8,7,4,15,14,3,11,5,2,12],
   [7,13,14,3,0,6,9,10,1,2,8,5,11,12,4,15,13,8,11,5,6,15,0,3,4,7,2,12,1,10,14,9,10,6,9,0,12,11,7,13,15,1,3,14,5,2,8,4,3,15,0,6,10,1,13,8,9,4,5,11,12,7,2,14],
   [2,12,4,1,7,10,11,6,8,5,3,15,13,0,14,9,14,11,2,12,4,7,13,1,5,0,15,10,3,9,8,6,4,2,1,11,10,13,7,8,15,9,12,5,6,3,0,14,11,8,12,7,1,14,2,13,6,15,0,9,10,4,5,3],
   [12,1,10,15,9,2,6,8,0,13,3,4,14,7,5,11,10,15,4,2,7,12,9,5,6,1,13,14,0,11,3,8,9,14,15,5,2,8,12,3,7,0,4,10,1,13,11,6,4,3,2,12,9,5,15,10,11,14,1,7,6,0,8,13],
   [4,11,2,14,15,0,8,13,3,12,9,7,5,10,6,1,13,0,11,7,4,9,1,10,14,3,5,12,2,15,8,6,1,4,11,13,12,3,7,14,10,15,6,8,0,5,9,2,6,11,13,8,1,4,10,7,9,5,0,15,14,2,3,12],
   [13,2,8,4,6,15,11,1,10,9,3,14,5,0,12,7,1,15,13,8,10,3,7,4,12,5,6,11,0,14,9,2,7,11,4,1,9,12,14,2,0,6,10,13,15,3,5,8,2,1,14,7,4,10,8,13,15,12,9,0,3,5,6,11]];
  const bits = b => { const o = []; for (const x of b) for (let i = 7; i >= 0; i--) o.push((x >> i) & 1); return o; };
  const unbits = a => { const o = new Uint8Array(a.length / 8); for (let i = 0; i < a.length; i++) o[i >> 3] |= a[i] << (7 - (i & 7)); return o; };
  const perm = (a, t) => t.map(i => a[i - 1]);
  function subkeys(key) {
    const k = perm(bits(key), PC1); let C = k.slice(0, 28), D = k.slice(28); const ks = [];
    for (let r = 0; r < 16; r++) { for (let s = 0; s < SH[r]; s++) { C.push(C.shift()); D.push(D.shift()); } ks.push(perm(C.concat(D), PC2)); }
    return ks;
  }
  function f(R, K) {
    const x = perm(R, E).map((v, i) => v ^ K[i]); const out = [];
    for (let s = 0; s < 8; s++) { const b = x.slice(6 * s, 6 * s + 6);
      const v = S[s][(b[0] << 5 | b[5] << 4) | (b[1] << 3 | b[2] << 2 | b[3] << 1 | b[4])];
      out.push(v >> 3 & 1, v >> 2 & 1, v >> 1 & 1, v & 1); }
    return perm(out, P);
  }
  function crypt(block, ks) { const b = perm(bits(block), IP); let L = b.slice(0, 32), R = b.slice(32);
    for (let r = 0; r < 16; r++) { const nR = f(R, ks[r]).map((v, i) => v ^ L[i]); L = R; R = nR; }
    return unbits(perm(R.concat(L), FP)); }
  ZC.DES = function (keyBytes) { const ks = subkeys(ZC.key(keyBytes, 8)), rk = ks.slice().reverse();
    return { bs: 8, enc: b => crypt(b, ks), dec: b => crypt(b, rk) }; };
})();

/* ------------------------------------------------------------ Blowfish (+ mcrypt "blowfish-compat")
 * P-array and S-boxes are the hex digits of pi; we compute them with BigInt
 * (Machin's formula) instead of pasting 4 KB of constants. */
let PI_WORDS = null;
function piWords(n) {
  if (PI_WORDS && PI_WORDS.length >= n) return PI_WORDS;
  const bitsNeeded = BigInt(32 * n + 64), ONE = 1n << bitsNeeded;
  const atanInv = x => { const X = BigInt(x), X2 = X * X; let term = ONE / X, sum = term, k = 1n, sign = -1n;
    while (term !== 0n) { term /= X2; const t = term / (2n * k + 1n); sum += sign * t; sign = -sign; k++; } return sum; };
  const pi = 16n * atanInv(5) - 4n * atanInv(239);          // pi * 2^bits
  let frac = pi - (3n << bitsNeeded);                         // fractional part
  const w = new Uint32Array(n);
  for (let i = 0; i < n; i++) { frac <<= 32n; w[i] = Number(frac >> bitsNeeded); frac &= ONE - 1n; }
  return (PI_WORDS = w);
}
ZC.Blowfish = function (keyBytes, compat = false) {
  const pw = piWords(18 + 1024), Pa = Uint32Array.from(pw.subarray(0, 18)), Sb = [0, 1, 2, 3].map(i => Uint32Array.from(pw.subarray(18 + 256 * i, 18 + 256 * (i + 1))));
  const key = typeof keyBytes === 'string' ? ZC.utf8(keyBytes) : keyBytes;
  const F = x => ((((Sb[0][x >>> 24] + Sb[1][(x >>> 16) & 255]) >>> 0) ^ Sb[2][(x >>> 8) & 255]) + Sb[3][x & 255]) >>> 0;
  function encw(l, r) { for (let i = 0; i < 16; i++) { l = (l ^ Pa[i]) >>> 0; r = (r ^ F(l)) >>> 0; [l, r] = [r, l]; }
    [l, r] = [r, l]; r = (r ^ Pa[16]) >>> 0; l = (l ^ Pa[17]) >>> 0; return [l, r]; }
  function decw(l, r) { for (let i = 17; i > 1; i--) { l = (l ^ Pa[i]) >>> 0; r = (r ^ F(l)) >>> 0; [l, r] = [r, l]; }
    [l, r] = [r, l]; r = (r ^ Pa[1]) >>> 0; l = (l ^ Pa[0]) >>> 0; return [l, r]; }
  let j = 0;
  for (let i = 0; i < 18; i++) { let d = 0; for (let k = 0; k < 4; k++) { d = ((d << 8) | key[j]) >>> 0; j = (j + 1) % key.length; } Pa[i] = (Pa[i] ^ d) >>> 0; }
  let l = 0, r = 0;
  for (let i = 0; i < 18; i += 2) { [l, r] = encw(l, r); Pa[i] = l; Pa[i + 1] = r; }
  for (let s = 0; s < 4; s++) for (let i = 0; i < 256; i += 2) { [l, r] = encw(l, r); Sb[s][i] = l; Sb[s][i + 1] = r; }
  const rd = compat ? le32 : be32, wr = compat ? putLE : putBE;
  return { bs: 8,
    enc(b) { const [x, y] = encw(rd(b, 0), rd(b, 4)); const o = new Uint8Array(8); wr(o, 0, x); wr(o, 4, y); return o; },
    dec(b) { const [x, y] = decw(rd(b, 0), rd(b, 4)); const o = new Uint8Array(8); wr(o, 0, x); wr(o, 4, y); return o; } };
};

/* ------------------------------------------------------------ RC2 (RFC 2268; mcrypt uses effective bits = 1024) */
(function () {
  const PT = ZC.unhex('d978f9c419ddb5ed28e9fd794aa0d89dc67e37832b76538e624c6488448bfba2179a59f587b34f1361456d8d09817d32bd8f40eb86b77b0bf09521225c6b4e8254d66593ce60b21c7356c014a78cf1dc1275ca1f3bbee4d1423dd430a33cb6266fbf0eda4669075727f21d9bbc944303f811c7f690ef3ee706c3d52fc8661ed708e8eade8052eef784aa72ac354d6a2a961ad2715a1549744b9fd05e0418a4ecc2e0416e0f51cbcc2491af50a1f47039997c3a8523b8b47afc02365b25559731' +
    '2d5dfa98e38a92ae05df2910676cbac9d300e6cfe19ea82c6316013f58e289a90d38341bab33ffb0bb480c5fb9b1cd2ec5f3db47e5a59c770aa62068fe7fc1ad');
  ZC.RC2 = function (keyBytes, effBits = 1024) {
    const key = typeof keyBytes === 'string' ? ZC.utf8(keyBytes) : keyBytes, T = key.length, L = new Uint8Array(128); L.set(key);
    for (let i = T; i < 128; i++) L[i] = PT[(L[i - 1] + L[i - T]) & 255];
    const T8 = (effBits + 7) >> 3, TM = 255 % (1 << (8 + effBits - 8 * T8));
    L[128 - T8] = PT[L[128 - T8] & TM];
    for (let i = 127 - T8; i >= 0; i--) L[i] = PT[L[i + 1] ^ L[i + T8]];
    const K = new Uint16Array(64); for (let i = 0; i < 64; i++) K[i] = L[2 * i] | (L[2 * i + 1] << 8);
    const r16l = (x, n) => ((x << n) | (x >> (16 - n))) & 0xffff, r16r = (x, n) => ((x >> n) | (x << (16 - n))) & 0xffff, S = [1, 2, 3, 5];
    return { bs: 8,
      enc(b) { const R = [b[0] | b[1] << 8, b[2] | b[3] << 8, b[4] | b[5] << 8, b[6] | b[7] << 8]; let j = 0;
        const mix = () => { for (let i = 0; i < 4; i++) { R[i] = (R[i] + K[j++] + (R[(i + 3) & 3] & R[(i + 2) & 3]) + (~R[(i + 3) & 3] & R[(i + 1) & 3])) & 0xffff; R[i] = r16l(R[i], S[i]); } };
        const mash = () => { for (let i = 0; i < 4; i++) R[i] = (R[i] + K[R[(i + 3) & 3] & 63]) & 0xffff; };
        for (let i = 0; i < 5; i++) mix(); mash(); for (let i = 0; i < 6; i++) mix(); mash(); for (let i = 0; i < 5; i++) mix();
        return Uint8Array.from([R[0] & 255, R[0] >> 8, R[1] & 255, R[1] >> 8, R[2] & 255, R[2] >> 8, R[3] & 255, R[3] >> 8]); },
      dec(b) { const R = [b[0] | b[1] << 8, b[2] | b[3] << 8, b[4] | b[5] << 8, b[6] | b[7] << 8]; let j = 63;
        const rmix = () => { for (let i = 3; i >= 0; i--) { R[i] = r16r(R[i], S[i]); R[i] = (R[i] - K[j--] - (R[(i + 3) & 3] & R[(i + 2) & 3]) - (~R[(i + 3) & 3] & R[(i + 1) & 3])) & 0xffff; } };
        const rmash = () => { for (let i = 3; i >= 0; i--) R[i] = (R[i] - K[R[(i + 3) & 3] & 63]) & 0xffff; };
        for (let i = 0; i < 5; i++) rmix(); rmash(); for (let i = 0; i < 6; i++) rmix(); rmash(); for (let i = 0; i < 5; i++) rmix();
        return Uint8Array.from([R[0] & 255, R[0] >> 8, R[1] & 255, R[1] >> 8, R[2] & 255, R[2] >> 8, R[3] & 255, R[3] >> 8]); } };
  };
})();

/* ------------------------------------------------------------ RC4 / arcfour (stream) */
ZC.RC4 = function (keyBytes, data) {
  const key = typeof keyBytes === 'string' ? ZC.utf8(keyBytes) : keyBytes, S = new Uint8Array(256);
  for (let i = 0; i < 256; i++) S[i] = i;
  for (let i = 0, j = 0; i < 256; i++) { j = (j + S[i] + key[i % key.length]) & 255; [S[i], S[j]] = [S[j], S[i]]; }
  const o = new Uint8Array(data.length);
  for (let n = 0, i = 0, j = 0; n < data.length; n++) { i = (i + 1) & 255; j = (j + S[i]) & 255; [S[i], S[j]] = [S[j], S[i]]; o[n] = data[n] ^ S[(S[i] + S[j]) & 255]; }
  return o;
};

/* ------------------------------------------------------------ Rijndael (any block size: 16/24/32 bytes) */
(function () {
  const S = new Uint8Array(256), Si = new Uint8Array(256);
  const xt = a => ((a << 1) ^ (a & 0x80 ? 0x11b : 0)) & 255;
  const mul = (a, b) => { let r = 0; while (b) { if (b & 1) r ^= a; a = xt(a); b >>= 1; } return r; };
  { let p = 1, q = 1; const inv = new Uint8Array(256);
    for (let i = 0; i < 255; i++) { inv[p] = 0; p = mul(p, 3); }
    for (let a = 1; a < 256; a++) for (let b = 1; b < 256; b++) if (mul(a, b) === 1) { inv[a] = b; break; }
    for (let i = 0; i < 256; i++) { const x = inv[i]; let s = x; for (let k = 1; k < 5; k++) s ^= ((x << k) | (x >> (8 - k))) & 255; S[i] = s ^ 0x63; Si[S[i]] = i; } }
  ZC.Rijndael = function (keyBytes, blockBytes = 16, keySize) {
    const ks = keySize || (keyBytes.length <= 16 ? 16 : keyBytes.length <= 24 ? 24 : 32);
    const key = ZC.key(keyBytes, ks), Nk = ks / 4, Nb = blockBytes / 4, Nr = Math.max(Nk, Nb) + 6;
    const W = []; for (let i = 0; i < Nk; i++) W.push(Array.from(key.subarray(4 * i, 4 * i + 4)));
    let rc = 1;
    for (let i = Nk; i < Nb * (Nr + 1); i++) { let t = W[i - 1].slice();
      if (i % Nk === 0) { t = [S[t[1]] ^ rc, S[t[2]], S[t[3]], S[t[0]]]; rc = xt(rc); }
      else if (Nk > 6 && i % Nk === 4) t = t.map(x => S[x]);
      W.push(W[i - Nk].map((x, j) => x ^ t[j])); }
    const sh = Nb === 8 ? [0, 1, 3, 4] : [0, 1, 2, 3];
    const addRK = (s, r) => { for (let c = 0; c < Nb; c++) for (let j = 0; j < 4; j++) s[4 * c + j] ^= W[r * Nb + c][j]; };
    const shift = (s, inv) => { const o = s.slice(); for (let r = 1; r < 4; r++) for (let c = 0; c < Nb; c++) {
        const src = inv ? (c - sh[r] + Nb) % Nb : (c + sh[r]) % Nb; o[4 * c + r] = s[4 * src + r]; } return o; };
    const mix = (s, m) => { for (let c = 0; c < Nb; c++) { const a = s.slice(4 * c, 4 * c + 4);
        for (let r = 0; r < 4; r++) s[4 * c + r] = mul(a[0], m[(4 - r) % 4]) ^ mul(a[1], m[(5 - r) % 4]) ^ mul(a[2], m[(6 - r) % 4]) ^ mul(a[3], m[(7 - r) % 4]); } };
    return { bs: blockBytes,
      enc(b) { let s = Array.from(b); addRK(s, 0);
        for (let r = 1; r <= Nr; r++) { s = s.map(x => S[x]); s = shift(s, false); if (r < Nr) mix(s, [2, 3, 1, 1]); addRK(s, r); }
        return Uint8Array.from(s); },
      dec(b) { let s = Array.from(b); addRK(s, Nr);
        for (let r = Nr - 1; r >= 0; r--) { s = shift(s, true); s = s.map(x => Si[x]); addRK(s, r); if (r > 0) mix(s, [14, 11, 13, 9]); }
        return Uint8Array.from(s); } };
  };
})();

/* ------------------------------------------------------------ Serpent (little-endian words, as in libmcrypt) */
(function () {
  const SB = [[3,8,15,1,10,6,5,11,14,13,4,2,7,0,9,12],[15,12,2,7,9,0,5,10,1,11,14,8,6,13,3,4],
              [8,6,7,9,3,12,10,15,13,1,14,4,0,11,5,2],[0,15,11,8,12,9,6,3,13,1,2,4,10,7,5,14],
              [1,15,8,3,12,0,11,6,2,5,4,10,9,14,7,13],[15,5,2,11,4,10,9,12,0,3,14,8,13,6,7,1],
              [7,2,12,5,8,4,6,11,14,9,1,15,13,3,10,0],[1,13,15,0,14,8,2,11,7,4,12,10,9,3,5,6]];
  function sbox(n, x) { const s = SB[n], o = [0, 0, 0, 0];
    for (let i = 0; i < 32; i++) { const v = s[((x[0] >>> i) & 1) | (((x[1] >>> i) & 1) << 1) | (((x[2] >>> i) & 1) << 2) | (((x[3] >>> i) & 1) << 3)];
      for (let k = 0; k < 4; k++) o[k] |= ((v >> k) & 1) << i; }
    return o.map(v => v >>> 0); }
  function LT(x) { let [a, b, c, d] = x; a = rotl(a, 13); c = rotl(c, 3); b = (b ^ a ^ c) >>> 0; d = (d ^ c ^ (a << 3)) >>> 0;
    b = rotl(b, 1); d = rotl(d, 7); a = (a ^ b ^ d) >>> 0; c = (c ^ d ^ (b << 7)) >>> 0; a = rotl(a, 5); c = rotl(c, 22); return [a, b, c, d]; }
  ZC.Serpent = function (keyBytes, keySize) {
    const ks = keySize || (keyBytes.length <= 16 ? 16 : keyBytes.length <= 24 ? 24 : 32), kb = ZC.key(keyBytes, ks);
    const w = new Array(140).fill(0); for (let i = 0; i < ks / 4; i++) w[i] = le32(kb, 4 * i);
    if (ks < 32) { const bitpos = ks * 8; w[bitpos >> 5] = (w[bitpos >> 5] | (1 << (bitpos & 31))) >>> 0; }
    for (let i = 0; i < 132; i++) w[i + 8] = rotl((w[i] ^ w[i + 3] ^ w[i + 5] ^ w[i + 7] ^ 0x9e3779b9 ^ i) >>> 0, 11);
    const K = []; for (let i = 0; i < 33; i++) K.push(sbox((35 - i) % 8, w.slice(8 + 4 * i, 12 + 4 * i)));
    return { bs: 16,
      enc(b) { let x = [le32(b, 0), le32(b, 4), le32(b, 8), le32(b, 12)];
        for (let r = 0; r < 32; r++) { x = x.map((v, i) => (v ^ K[r][i]) >>> 0); x = sbox(r % 8, x); if (r < 31) x = LT(x); else x = x.map((v, i) => (v ^ K[32][i]) >>> 0); }
        const o = new Uint8Array(16); x.forEach((v, i) => putLE(o, 4 * i, v)); return o; } };
  };
})();

/* ------------------------------------------------------------ Twofish */
(function () {
  const T = [[[8,1,7,13,6,15,3,2,0,11,5,9,14,12,10,4],[14,12,11,8,1,2,3,5,15,4,10,6,7,0,9,13],[11,10,5,14,6,13,9,0,12,8,15,3,2,4,7,1],[13,7,15,4,1,2,6,14,9,11,3,0,8,5,12,10]],
             [[2,8,11,13,15,7,6,14,3,1,9,4,0,10,12,5],[1,14,2,11,4,12,3,7,6,13,10,5,15,9,0,8],[4,12,7,5,1,6,9,10,0,14,13,8,2,11,3,15],[11,9,5,1,12,3,13,14,6,4,7,15,2,0,8,10]]];
  const ror4 = x => ((x >> 1) | (x << 3)) & 15;
  const Q = T.map(t => { const q = new Uint8Array(256); for (let x = 0; x < 256; x++) {
    let a = x >> 4, b = x & 15; let a1 = a ^ b, b1 = (a ^ ror4(b) ^ (8 * a)) & 15; a = t[0][a1]; b = t[1][b1];
    a1 = a ^ b; b1 = (a ^ ror4(b) ^ (8 * a)) & 15; a = t[2][a1]; b = t[3][b1]; q[x] = 16 * b + a; } return q; });
  const gm = (a, b, p) => { let r = 0; while (b) { if (b & 1) r ^= a; a <<= 1; if (a & 256) a ^= p; b >>= 1; } return r; };
  const MDS = [[0x01,0xEF,0x5B,0x5B],[0x5B,0xEF,0xEF,0x01],[0xEF,0x5B,0x01,0xEF],[0xEF,0x01,0xEF,0x5B]];
  const RS = [[0x01,0xA4,0x55,0x87,0x5A,0x58,0xDB,0x9E],[0xA4,0x56,0x82,0xF3,0x1E,0xC6,0x68,0xE5],[0x02,0xA1,0xFC,0xC1,0x47,0xAE,0x3D,0x19],[0xA4,0x55,0x87,0x5A,0x58,0xDB,0x9E,0x03]];
  const q0 = Q[0], q1 = Q[1];
  function h(X, L) { // X word, L array of words (k entries)
    let y = [X & 255, (X >>> 8) & 255, (X >>> 16) & 255, X >>> 24]; const k = L.length, lb = i => [L[i] & 255, (L[i] >>> 8) & 255, (L[i] >>> 16) & 255, L[i] >>> 24];
    if (k === 4) { const l = lb(3); y = [q1[y[0]] ^ l[0], q0[y[1]] ^ l[1], q0[y[2]] ^ l[2], q1[y[3]] ^ l[3]]; }
    if (k >= 3) { const l = lb(2); y = [q1[y[0]] ^ l[0], q1[y[1]] ^ l[1], q0[y[2]] ^ l[2], q0[y[3]] ^ l[3]]; }
    const l1 = lb(1), l0 = lb(0);
    y = [q1[q0[q0[y[0]] ^ l1[0]] ^ l0[0]], q0[q0[q1[y[1]] ^ l1[1]] ^ l0[1]], q1[q1[q0[y[2]] ^ l1[2]] ^ l0[2]], q0[q1[q1[y[3]] ^ l1[3]] ^ l0[3]]];
    let z = 0; for (let i = 0; i < 4; i++) { let v = 0; for (let j = 0; j < 4; j++) v ^= gm(MDS[i][j], y[j], 0x169); z |= v << (8 * i); }
    return z >>> 0; }
  ZC.Twofish = function (keyBytes, keySize) {
    const ks = keySize || (keyBytes.length <= 16 ? 16 : keyBytes.length <= 24 ? 24 : 32), m = ZC.key(keyBytes, ks), k = ks / 8;
    const Me = [], Mo = [], Sv = [];
    for (let i = 0; i < k; i++) { Me.push(le32(m, 8 * i)); Mo.push(le32(m, 8 * i + 4));
      let s = 0; for (let r = 0; r < 4; r++) { let v = 0; for (let j = 0; j < 8; j++) v ^= gm(RS[r][j], m[8 * i + j], 0x14d); s |= v << (8 * r); } Sv.unshift(s >>> 0); }
    const K = []; const rho = 0x01010101;
    for (let i = 0; i < 20; i++) { const A = h(Math.imul(2 * i, rho) >>> 0, Me), B = rotl(h(Math.imul(2 * i + 1, rho) >>> 0, Mo), 8);
      K.push((A + B) >>> 0, rotl((A + 2 * B) >>> 0, 9)); }
    const g = X => h(X, Sv);
    return { bs: 16,
      enc(b) { let R = [0, 1, 2, 3].map(i => (le32(b, 4 * i) ^ K[i]) >>> 0);
        for (let r = 0; r < 16; r++) { const T0 = g(R[0]), T1 = g(rotl(R[1], 8));
          const F0 = (T0 + T1 + K[2 * r + 8]) >>> 0, F1 = (T0 + 2 * T1 + K[2 * r + 9]) >>> 0;
          const n2 = rotr((R[2] ^ F0) >>> 0, 1), n3 = (rotl(R[3], 1) ^ F1) >>> 0; R = [n2, n3, R[0], R[1]]; }
        const o = new Uint8Array(16); for (let i = 0; i < 4; i++) putLE(o, 4 * i, (R[(i + 2) % 4] ^ K[i + 4]) >>> 0); return o; } };
  };
})();

/* ------------------------------------------------------------ SAFER+ (libmcrypt / Gladman byte layout) */
(function () {
  const E = new Uint8Array(256), Lg = new Uint8Array(256);
  { let v = 1; for (let i = 0; i < 256; i++) { E[i] = v & 255; Lg[v & 255] = i; v = (v * 45) % 257; } }
  // mcrypt reverses the order of the 32-bit words of key and block (words stay little-endian inside)
  const wrev = b => { const o = new Uint8Array(b.length), n = b.length / 4; for (let i = 0; i < n; i++) o.set(b.subarray(4 * (n - 1 - i), 4 * (n - i)), 4 * i); return o; };
  function fr(x, kp, off) {
    const k = i => kp[off + i];
    for (const i of [0, 3, 4, 7, 8, 11, 12, 15]) x[i] = (E[x[i] ^ k(i)] + k(16 + i)) & 255;
    for (const i of [1, 2, 5, 6, 9, 10, 13, 14]) x[i] = Lg[(x[i] + k(i)) & 255] ^ k(16 + i);
    const pht = (a, b) => { x[a] = (x[a] + x[b]) & 255; x[b] = (x[b] + x[a]) & 255; };   // x[a]+=x[b]; x[b]+=x[a]
    [[1,0],[3,2],[5,4],[7,6],[9,8],[11,10],[13,12],[15,14]].forEach(([a, b]) => pht(a, b));
    [[7,0],[1,2],[3,4],[5,6],[11,8],[9,10],[15,12],[13,14]].forEach(([a, b]) => pht(a, b));
    [[3,0],[15,2],[7,4],[1,6],[5,8],[13,10],[11,12],[9,14]].forEach(([a, b]) => pht(a, b));
    [[13,0],[5,2],[9,4],[11,6],[15,8],[1,10],[3,12],[7,14]].forEach(([a, b]) => pht(a, b));
    let t = x[0]; x[0] = x[14]; x[14] = x[12]; x[12] = x[10]; x[10] = x[2]; x[2] = x[8]; x[8] = x[4]; x[4] = t;
    t = x[1]; x[1] = x[7]; x[7] = x[11]; x[11] = x[5]; x[5] = x[13]; x[13] = t;
    t = x[15]; x[15] = x[3]; x[3] = t;
  }
  ZC.SaferPlus = function (keyBytes, keySize) {
    const ks = keySize || (keyBytes.length <= 16 ? 16 : keyBytes.length <= 24 ? 24 : 32);
    const lk = new Uint8Array(ks + 1); lk.set(wrev(ZC.key(keyBytes, ks)));
    const L = new Uint8Array(16 * (2 * (ks === 16 ? 8 : ks === 24 ? 12 : 16) + 1) + 16);
    for (let i = 0; i < ks; i++) { lk[ks] ^= lk[i]; L[i] = lk[i]; }
    for (let i = 0; i < ks; i++) {
      for (let j = 0; j <= ks; j++) lk[j] = ((lk[j] << 3) | (lk[j] >> 5)) & 255;
      const kk = 17 * i + 35, l = 16 * i + 16; let m = i + 1;
      for (let j = 0; j < 16; j++) { L[l + j] = (lk[m] + (i < 16 ? E[E[(kk + j) & 255]] : E[(kk + j) & 255])) & 255; m = m === ks ? 0 : m + 1; }
    }
    const rounds = ks === 16 ? 8 : ks === 24 ? 12 : 16;
    return { bs: 16,
      enc(b) { const x = wrev(b);
        for (let r = 0; r < rounds; r++) fr(x, L, 32 * r);
        const kp = 16 * ks;
        for (const i of [0, 3, 4, 7, 8, 11, 12, 15]) x[i] ^= L[kp + i];
        for (const i of [1, 2, 5, 6, 9, 10, 13, 14]) x[i] = (x[i] + L[kp + i]) & 255;
        return wrev(x); } };
  };
})();

/* ------------------------------------------------------------ LOKI97 (libmcrypt / Gladman layout; always a 256-bit key buffer) */
(function () {
  const ffm = (a, b, tpow, mpol) => { let s = 0; const m = 1 << tpow; while (b) { if (b & 1) s ^= a; b >>>= 1; a <<= 1; if (a & m) a ^= mpol; } return s; };
  const sb1 = new Uint8Array(8192), sb2 = new Uint8Array(2048), prm = [];
  for (let i = 0; i < 8192; i++) { const j = i ^ 8191; sb1[i] = ffm(ffm(j, j, 13, 0x2911), j, 13, 0x2911) & 255; }
  for (let i = 0; i < 2048; i++) { const j = i ^ 2047; sb2[i] = ffm(ffm(j, j, 11, 0xaa7), j, 11, 0xaa7) & 255; }
  for (let i = 0; i < 256; i++) prm.push([(((i & 1) << 7) | ((i & 2) << 14) | ((i & 4) << 21) | ((i & 8) << 28)) >>> 0,
                                          (((i & 16) << 3) | ((i & 32) << 10) | ((i & 64) << 17) | ((i & 128) << 24)) >>> 0]);
  // 64-bit values are [lo, hi]
  const add = (x, y) => { const lo = (x[0] + y[0]) >>> 0; const c = lo < y[0] ? 1 : 0; x[0] = lo; x[1] = (x[1] + y[1] + c) >>> 0; };
  const sub = (x, y) => { const xs = x[0]; x[0] = (x[0] - y[0]) >>> 0; x[1] = (x[1] - y[1] - (x[0] > xs ? 1 : 0)) >>> 0; };
  function f(res, inp, key) {
    const t0 = ((inp[0] & ~key[0]) | (inp[1] & key[0])) >>> 0, t1 = ((inp[1] & ~key[0]) | (inp[0] & key[0])) >>> 0;
    let p0 = 0, p1 = 0, i;
    const put = (v, s) => { p0 |= prm[v][0] >>> s; p1 |= prm[v][1] >>> s; };
    put(sb1[((t1 >>> 24) | (t0 << 8)) & 8191], 7); put(sb2[(t1 >>> 16) & 2047], 6); put(sb1[(t1 >>> 8) & 8191], 5); put(sb2[t1 & 2047], 4);
    put(sb2[((t0 >>> 24) | (t1 << 8)) & 2047], 3); put(sb1[(t0 >>> 16) & 8191], 2); put(sb2[(t0 >>> 8) & 2047], 1); put(sb1[t0 & 8191], 0);
    p0 >>>= 0; p1 >>>= 0; const k1 = key[1], H1 = 8191 & ~255, H2 = 2047 & ~255;
    res[0] = (res[0] ^ (sb1[(p0 & 255) | ((k1 << 8) & H1)] | (sb1[((p0 >>> 8) & 255) | ((k1 << 3) & H1)] << 8) | (sb2[((p0 >>> 16) & 255) | ((k1 >>> 2) & H2)] << 16) | (sb2[(p0 >>> 24) | ((k1 >>> 5) & H2)] << 24))) >>> 0;
    res[1] = (res[1] ^ (sb1[(p1 & 255) | ((k1 >>> 8) & H1)] | (sb1[((p1 >>> 8) & 255) | ((k1 >>> 13) & H1)] << 8) | (sb2[((p1 >>> 16) & 255) | ((k1 >>> 18) & H2)] << 16) | (sb2[(p1 >>> 24) | ((k1 >>> 21) & H2)] << 24))) >>> 0;
  }
  ZC.LOKI97 = function (keyBytes) {
    const kb = ZC.key(keyBytes, 32), w = i => le32(kb, 4 * i);
    let k4 = [w(1), w(0)], k3 = [w(3), w(2)], k2 = [w(5), w(4)], k1 = [w(7), w(6)];
    const delta = [0x7f4a7c15, 0x9e3779b9], del = delta.slice(), SK = [];
    for (let i = 0; i < 48; i++) { const tt = k1.slice(); add(tt, k3); add(tt, del); add(del, delta);
      const sk = k4.slice(); k4 = k3.slice(); k3 = k2.slice(); k2 = k1.slice(); k1 = sk; f(k1, tt, k3); SK.push(k1[0], k1[1]); }
    const r = (l, rr, o) => { add(l, [SK[o], SK[o + 1]]); f(rr, l, [SK[o + 2], SK[o + 3]]); add(l, [SK[o + 4], SK[o + 5]]); };
    const ir = (l, rr, o) => { sub(l, [SK[o + 4], SK[o + 5]]); f(rr, l, [SK[o + 2], SK[o + 3]]); sub(l, [SK[o], SK[o + 1]]); };
    const load = b => { const A = [le32(b, 12), le32(b, 8)], B = [le32(b, 4), le32(b, 0)]; return [A, B]; };
    const store = (A, B) => { const o = new Uint8Array(16); putLE(o, 12, B[0]); putLE(o, 8, B[1]); putLE(o, 4, A[0]); putLE(o, 0, A[1]); return o; };
    return { bs: 16,
      enc(b) { const [A, B] = load(b); for (let i = 0; i < 16; i++) { if (i % 2 === 0) r(A, B, 6 * i); else r(B, A, 6 * i); } return store(A, B); },
      dec(b) { const [A, B] = load(b); for (let i = 15; i >= 0; i--) { if ((15 - i) % 2 === 0) ir(A, B, 6 * i); else ir(B, A, 6 * i); } return store(A, B); } };
  };
})();

/* ============================================================ classical layers */
const UP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', LO = 'abcdefghijklmnopqrstuvwxyz';
/* ROT-n on letters only (case kept) */
ZC.rot = (s, k) => s.replace(/[a-z]/g, c => LO[(LO.indexOf(c) + k % 26 + 26) % 26]).replace(/[A-Z]/g, c => UP[(UP.indexOf(c) + k % 26 + 26) % 26]);
/* Beaufort over an arbitrary alphabet; symbols outside the alphabet pass through and do not advance the key. Self-inverse. */
ZC.beaufort = (s, key, alpha = UP + LO) => { let j = 0, o = '';
  for (const c of s) { const i = alpha.indexOf(c); if (i < 0) { o += c; continue; }
    o += alpha[(alpha.indexOf(key[j % key.length]) - i + 2 * alpha.length) % alpha.length]; j++; } return o; };
/* Bacon, 26-letter (A=AAAAA ... Z=BBAAB) */
ZC.baconDecode = s => s.split(/\s+/).filter(Boolean).map(w => { let o = '';
  for (let i = 0; i + 5 <= w.length; i += 5) { const g = w.substr(i, 5); if (!/^[AB]{5}$/.test(g)) { o += '?'; continue; }
    const v = parseInt(g.replace(/A/g, '0').replace(/B/g, '1'), 2); o += v < 26 ? UP[v] : '?'; }
  if (w.length % 5) o += '?'; return o; }).join(' ');
ZC.baconEncode = s => s.toUpperCase().replace(/[^A-Z ]/g, '').split(/\s+/).filter(Boolean)
  .map(w => Array.from(w, c => UP.indexOf(c).toString(2).padStart(5, '0').replace(/0/g, 'A').replace(/1/g, 'B')).join('')).join(' ');
/* simple substitution: cipher letter index -> alphabet[index] */
ZC.substitute = (s, alphabet) => s.replace(/[a-z]/g, c => alphabet[LO.indexOf(c)]);
ZC.unsubstitute = (s, alphabet) => s.replace(/[a-z]/g, c => LO[alphabet.indexOf(c)]);
/* Playfair (5x5, I=J); decrypt expects even length */
ZC.playfair = function (key) {
  const g = []; for (let c of (key.toLowerCase() + 'abcdefghiklmnopqrstuvwxyz')) { if (c === 'j') c = 'i'; if (LO.includes(c) && !g.includes(c)) g.push(c); }
  const pos = {}; g.forEach((c, i) => { pos[c] = [Math.floor(i / 5), i % 5]; });
  const run = (t, d) => { let o = ''; t = t.toLowerCase().replace(/j/g, 'i').replace(/[^a-z]/g, '');
    for (let i = 0; i + 1 < t.length; i += 2) { const [ra, ca] = pos[t[i]], [rb, cb] = pos[t[i + 1]];
      if (ra === rb) o += g[ra * 5 + (ca + d + 5) % 5] + g[rb * 5 + (cb + d + 5) % 5];
      else if (ca === cb) o += g[((ra + d + 5) % 5) * 5 + ca] + g[((rb + d + 5) % 5) * 5 + cb];
      else o += g[ra * 5 + cb] + g[rb * 5 + ca]; } return o; };
  const prep = t => { t = t.toLowerCase().replace(/j/g, 'i').replace(/[^a-z]/g, ''); let o = '';
    for (let i = 0; i < t.length;) { const a = t[i], b = t[i + 1]; if (b === undefined) { o += a + 'x'; i++; } else if (a === b) { o += a + 'x'; i++; } else { o += a + b; i += 2; } } return o; };
  return { grid: g, enc: t => run(prep(t), 1), dec: t => run(t, -1), prep };
};
/* Trifid, 27 symbols, coordinate order (layer, column, row) as used by Rev-11; period 0 = whole text */
ZC.trifid = function (alpha = LO + '.', period = 0) {
  const co = i => [Math.floor(i / 9), i % 3, Math.floor(i / 3) % 3];
  const pos = {}, inv = {}; Array.from(alpha).forEach((c, i) => { const k = co(i); pos[c] = k; inv[k.join()] = c; });
  const blocks = t => { const P = period || t.length, b = []; for (let s = 0; s < t.length; s += P) b.push(t.slice(s, s + P)); return b; };
  return {
    dec: t => blocks(t).map(b => { const n = b.length, d = Array.from(b).flatMap(c => pos[c]); let o = '';
      for (let i = 0; i < n; i++) o += inv[[d[i], d[n + i], d[2 * n + i]].join()]; return o; }).join(''),
    enc: t => blocks(t).map(b => { const n = b.length, rows = [[], [], []];
      for (const c of b) pos[c].forEach((v, k) => rows[k].push(v)); const d = rows.flat(); let o = '';
      for (let i = 0; i < n; i++) o += inv[[d[3 * i], d[3 * i + 1], d[3 * i + 2]].join()]; return o; }).join('') };
};
/* CrypTool-Online (2008-2020) AMSCO, faithful to class.amsco.php including its bug:
 * cells alternate 2,1,2,1... continuously; columns are labelled by key digits and
 * read out for labels 1..len(key) only, so a column labelled "0" is silently dropped. */
ZC.amscoCrypTool = function (text, key, dropZero = true) {
  const L = key.length, rows = []; let n = 1, col = 0, row = [];
  for (let p = 0; p < text.length;) { const anz = 1 + (n % 2); row.push(text.substr(p, anz)); p += anz; n++;
    if (++col === L) { rows.push(row); row = []; col = 0; } }
  if (row.length) rows.push(row);
  let out = '';
  const labels = []; for (let lab = dropZero ? 1 : 0; lab <= L; lab++) labels.push(String(lab));
  for (const lab of labels) { const c = key.indexOf(lab); if (c < 0) continue; for (const r of rows) if (r[c] !== undefined) out += r[c]; }
  return out;
};
/* Inverse AMSCO for a full-length ciphertext; with dropZero, the zero column comes back as '?' placeholders */
ZC.amscoInvert = function (ct, key, plainLen, dropZero = true) {
  const L = key.length, rows = []; let n = 1, col = 0, row = [];
  for (let p = 0; p < plainLen;) { const anz = Math.min(1 + (n % 2), plainLen - p); row.push(anz); p += anz; n++;
    if (++col === L) { rows.push(row); row = []; col = 0; } }
  if (row.length) rows.push(row);
  const cells = rows.map(r => r.map(() => '')); let q = 0;
  for (let lab = 0; lab <= L; lab++) { const c = key.indexOf(String(lab)); if (c < 0) continue;
    for (let r = 0; r < rows.length; r++) if (rows[r][c] !== undefined) {
      if (lab === 0 && dropZero) cells[r][c] = '?'.repeat(rows[r][c]); else { cells[r][c] = ct.substr(q, rows[r][c]); q += rows[r][c]; } } }
  return cells.map(r => r.join('')).join('');
};
ZC.group5 = s => s.match(/.{1,5}/g).join(' ');

/* ------------------------------------------------------------ Rev-7 rebuild:
 * undo the presentation (reverse + regroup), invert AMSCO leaving the dropped
 * column as unknown nibbles, then search every filling whose CFB-8 decryption
 * is text. Returns all surviving complete ciphertexts. */
/* full (pre-AMSCO) length that the buggy CrypTool output of length obsLen came from */
ZC.amscoFullLen = function (obsLen, key = '1947038265') {
  for (let full = obsLen; full < obsLen * 2 + 4; full++) if (full % 2 === 0 && ZC.amscoCrypTool('x'.repeat(full), key).length === obsLen) return full;
  return -1; };
ZC.rev7LayoutFromHex = function (hex) {
  const n = hex.length, known = new Uint8Array(n >> 1), mask = new Uint8Array(n >> 1);
  for (let i = 0; i < n; i++) { const c = hex[i]; if (c === '?') continue; const v = parseInt(c, 16), b = i >> 1;
    if (i & 1) { known[b] |= v; mask[b] |= 0x0f; } else { known[b] |= v << 4; mask[b] |= 0xf0; } }
  return { hex, known, mask }; };
ZC.rev7Layout = function (paper, key = '1947038265', fullLen) {
  const flat = ZC.reverse(paper.trim().split(/\s+/).join(' ')).replace(/\s+/g, '');
  const lay = ZC.rev7LayoutFromHex(ZC.amscoInvert(flat, key, fullLen || ZC.amscoFullLen(flat.length, key)));
  lay.flat = flat; return lay;
};
/* text filter: printable ASCII, LF, and only these complete UTF-8 typographic marks: ‘ ’ “ ” – — … */
ZC.rev7Text = { ascii: (() => { const a = new Uint8Array(256); for (let b = 0x20; b < 0x7f; b++) a[b] = 1; a[0x0a] = 1; return a; })(),
  third: new Set([0x98, 0x99, 0x9c, 0x9d, 0x93, 0x94, 0xa6]) };
/* utf-8 state: 0 = expect new char, 1 = saw E2, 2 = saw E2 80 */
ZC.rev7Step = (state, b) => { const T = ZC.rev7Text;
  if (state === 0) return T.ascii[b] ? 0 : b === 0xe2 ? 1 : -1;
  if (state === 1) return b === 0x80 ? 2 : -1;
  return T.third.has(b) ? 0 : -1; };
ZC.rev7Search = function (layout, opts = {}) {
  const bf = ZC.Blowfish(opts.key || 'Zombies', true), iv = ZC.asciiIV(8), { known, mask } = layout, N = known.length, limit = opts.limit || 200000;
  let paths = [{ c: new Uint8Array(0), s: 0 }]; const frontier = [];
  for (let j = 0; j < N; j++) {
    const next = [], m = mask[j], kv = known[j], free = (~m) & 0xff;
    for (const p of paths) {
      const reg = j < 8 ? ZC.concat(iv.subarray(j), p.c.subarray(0, j)) : p.c.subarray(j - 8, j);
      const k = bf.enc(reg)[0];
      for (let u = 0; u < 256; u++) { if ((u & free) !== u) continue; const c = kv | u, st = ZC.rev7Step(p.s, c ^ k);
        if (st >= 0) next.push({ c: ZC.concat(p.c, Uint8Array.of(c)), s: st }); }
    }
    paths = next; frontier.push(paths.length);
    if (paths.length > limit) throw new Error('frontier too large at byte ' + j + ': ' + paths.length);
    if (!paths.length) break;
  }
  return { candidates: paths.filter(p => p.s === 0).map(p => p.c), frontier };
};
/* rank candidate plaintexts by English character frequencies (letters/space high, odd symbols low) */
ZC.englishScore = (() => { const f = { ' ': 18, e: 10, t: 7.5, a: 6.5, o: 6.3, i: 5.7, n: 5.7, s: 5.3, h: 5.1, r: 4.9, d: 3.5, l: 3.3, u: 2.3, c: 2.2, m: 2, w: 1.9, f: 1.8, g: 1.6, y: 1.6, p: 1.5, b: 1.2, v: 0.8, k: 0.6, '.': 1, ',': 1, x: 0.15, j: 0.12, q: 0.08, z: 0.06, '\n': 0.5, "'": 0.3, '’': 0.3, '‘': 0.2, '-': 0.2, '!': 0.1, '?': 0.1, ':': 0.1 };
  return t => { let s = 0; for (const ch of t) { const lo = ch.toLowerCase(); const v = f[lo] !== undefined ? f[lo] * (ch !== lo ? 0.3 : 1) : /[0-9]/.test(ch) ? 0.3 : 0.002; s += Math.log(v); } return s / Math.max(1, t.length); }; })();

/*@@MORE@@*/




if (typeof module !== 'undefined' && module.exports) module.exports = ZC; else root.ZC = ZC;
})(typeof window !== 'undefined' ? window : globalThis);
