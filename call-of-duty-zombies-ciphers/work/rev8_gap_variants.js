// Rev-8 gap: every 10-byte opening within 2 substitutions of seed phrases fixes the 13 lost ciphertext bytes and so the last 6 gap bytes.
// usage: node work/rev8_gap_variants.js ./zcrypto.js data/public_transcriptions   (5.3M openings, ~8 s; prints printable completions: none found)
const ZC = require(require('path').resolve(process.argv[2])); const fs = require('fs'); const D = process.argv[3];
const pairs0 = fs.readFileSync(D + '/rev8.txt', 'utf8').trim().split(/\s+/);
const ins = pairs0.slice(0, 131).concat(['63'], pairs0.slice(131));
const bf = ZC.Blowfish('Zombies', true);
const C = ZC.unhex(ZC.reverse(ZC.latin1(ZC.unhex(ins.join(''))).replace(/\s+/g, '')));
const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
const isB64 = new Uint8Array(256); for (const c of B64) isB64[c.charCodeAt(0)] = 1;
// precompute register state after "ZS1": fixed. Prefix-incremental encryption to avoid recomputation.
const base = Uint8Array.from(C.slice(1095, 1103));
function test(x) { // x: 10-byte array
  const b = [0x65, 0x2d, ...x]; // "e-" + X0..X9  -> 12 bytes -> 16 b64 chars
  let t = ''; for (let i = 0; i < 12; i += 3) { const n = (b[i] << 16) | (b[i + 1] << 8) | b[i + 2]; t += B64[n >> 18 & 63] + B64[n >> 12 & 63] + B64[n >> 6 & 63] + B64[n & 63]; }
  if (t.slice(0, 3) !== 'ZS1') return null;
  const reg = Uint8Array.from(base);
  for (let i = 3; i < 16; i++) { const k = bf.enc(reg)[0]; const c = t.charCodeAt(i) ^ k; reg.copyWithin(0, 1); reg[7] = c; }
  let out = '';
  for (let i = 0; i < 8; i++) { const k = bf.enc(reg)[0]; const p = C[1103 + i] ^ k; if (!isB64[p]) return null; out += String.fromCharCode(p); reg.copyWithin(0, 1); reg[7] = C[1103 + i]; }
  return ZC.latin1(ZC.unb64(out));
}
const seeds = ['I know he ', 'I know He ', 'I Know he ', 'I know it ', 'I just kno', 'I know tha', 'I know Fat', 'I know Mon', 'I think he', 'I feel he ', 'I hope he ', 'I know dad', 'I know Dad'];
const chars = []; for (let c = 0x20; c < 0x7f; c++) chars.push(c);
let n = 0; const hits = [];
for (const s of seeds) { const x0 = Array.from(s, c => c.charCodeAt(0));
  for (let i = 0; i < 10; i++) for (const a of chars) { const x1 = x0.slice(); x1[i] = a;
    for (let j = i; j < 10; j++) for (const b of (j === i ? [a] : chars)) { const x = x1.slice(); x[j] = b; n++;
      const r = test(x); if (r !== null && /^[ -~]{6}$/.test(r)) hits.push(String.fromCharCode(...x) + '|' + r); } } }
console.log('tested', n, 'printable hits', hits.length); console.log(hits.join('\n'));
