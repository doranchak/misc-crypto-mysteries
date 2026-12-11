// Tiny-USB number video: full encode/decode chain (embedded in index.html).
const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
function b64enc(str) {               // latin1 string -> base64
  let out = '', i = 0;
  for (; i + 2 < str.length; i += 3) {
    const n = (str.charCodeAt(i) << 16) | (str.charCodeAt(i + 1) << 8) | str.charCodeAt(i + 2);
    out += B64[n >> 18 & 63] + B64[n >> 12 & 63] + B64[n >> 6 & 63] + B64[n & 63];
  }
  const r = str.length - i;
  if (r === 1) { const n = str.charCodeAt(i) << 16; out += B64[n >> 18 & 63] + B64[n >> 12 & 63] + '=='; }
  if (r === 2) { const n = (str.charCodeAt(i) << 16) | (str.charCodeAt(i + 1) << 8); out += B64[n >> 18 & 63] + B64[n >> 12 & 63] + B64[n >> 6 & 63] + '='; }
  return out;
}
function b64blk(s) {                 // one 4-char block -> 3 char codes (or null)
  let n = 0;
  for (const c of s) { const i = B64.indexOf(c); if (i < 0) return null; n = n * 64 + i; }
  return [n >> 16 & 255, n >> 8 & 255, n & 255];
}
function b64decLenient(s) {
  let out = '';
  for (let k = 0; k + 4 <= s.length; k += 4) { const b = b64blk(s.slice(k, k + 4)); out += b ? String.fromCharCode(...b) : '???'; }
  return out;
}
const caesar = (t, k) => t.replace(/[a-z]/g, c => String.fromCharCode((c.charCodeAt(0) - 97 + k + 26) % 26 + 97))
                          .replace(/[A-Z]/g, c => String.fromCharCode((c.charCodeAt(0) - 65 + k + 26) % 26 + 65));
// ---------- encoder ----------
function encode(plain, scheme) {
  const L6 = caesar(plain, 5);                                            // Caesar +5
  const L5 = [...L6].map(c => c.charCodeAt(0)).join(' ') + ' ';           // decimal ASCII
  let L4;
  if (scheme === 'B') L4 = b64enc(L5);                                    // base64
  else L4 = [...L5].map(c => c.charCodeAt(0).toString(16)).join('');      // hex
  const L3 = [...L4].map(c => c.charCodeAt(0).toString(2)).join(' ') + ' ';  // binary
  const L2 = b64enc(L3).replace(/=+$/, '');                               // base64
  return [...L2.toUpperCase()].map(c => c.charCodeAt(0) - 64);           // A1Z26 (case lost); '+','/', digits never occur here
}
// ---------- decoder ----------
function restoreCase(up, allowed) {
  let out = '', bad = 0;
  for (let k = 0; k + 4 <= up.length; k += 4) {
    const blk = up.slice(k, k + 4); let found = null;
    for (let m = 0; m < 16 && !found; m++) {
      const s = [...blk].map((c, i) => (m >> i & 1) ? c.toLowerCase() : c).join('');
      const b = b64blk(s);
      if (b && b.every(x => allowed.includes(x))) found = s;
    }
    if (!found) { bad++; found = blk; }
    out += found;
  }
  return [out, bad];
}
function decode(nums) {
  const up = nums.map(n => String.fromCharCode(64 + n)).join('');
  const allowed = [48, 49, 32];
  let best = null;
  for (let ph = 0; ph < 4; ph++) { const [s, bad] = restoreCase(up.slice(ph), allowed); if (!best || bad < best.bad) best = { ph, s, bad }; }
  const L3 = b64decLenient(best.s);
  const L4 = L3.split(' ').filter(w => w).map(w => /^[01]+$/.test(w) ? String.fromCharCode(parseInt(w, 2)) : '?').join('');
  let L5, scheme;
  if ((L4.match(/[A-Za-z]/g) || []).length > L4.length * 0.3) {
    scheme = 'B'; let bb = null;
    for (let p = 0; p < 4; p++) { const t = b64decLenient(L4.slice(p)); const sc = (t.match(/[0-9 ]/g) || []).length; if (!bb || sc > bb[0]) bb = [sc, t]; }
    L5 = bb[1];
  } else {
    scheme = 'A'; const h = L4.replace(/[^0-9a-f]/gi, ''); let bb = null;
    for (let p = 0; p < 2; p++) { let t = ''; for (let i = p; i + 2 <= h.length; i += 2) t += String.fromCharCode(parseInt(h.slice(i, i + 2), 16)); const sc = (t.match(/[0-9 ]/g) || []).length; if (!bb || sc > bb[0]) bb = [sc, t]; }
    L5 = bb[1];
  }
  const L6 = L5.split(' ').filter(w => /^\d+$/.test(w)).map(w => String.fromCharCode(+w)).join('');
  return { scheme, phase: best.ph, badBlocks: best.bad, L2: best.s, L3, L4, L5, L6, plain: caesar(L6, -5) };
}
if (typeof module !== 'undefined') module.exports = { encode, decode, caesar, b64enc };
// ---------- scheme W: OP's earlier r/Weird video ----------
function encodeW(plain) {
  const L1 = [...plain].map(c => c.charCodeAt(0).toString(36)).join(' ') + ' ';
  const L2 = [...L1].map(c => c.charCodeAt(0).toString(2)).join(' ') + ' ';
  const L3 = [...L2].map(c => c.charCodeAt(0) + ' ').join('');
  const L4 = b64enc(L3).replace(/=+$/, '');
  return [...caesar(L4, 13).toUpperCase()].map(c => c.charCodeAt(0) - 64);
}
function decodeW(nums) {
  const up = caesar(nums.map(n => String.fromCharCode(64 + n)).join(''), 13);
  const allowed = [32, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57];
  let best = null;
  for (let ph = 0; ph < 4; ph++) { const [s, bad] = restoreCase(up.slice(ph), allowed); if (!best || bad < best.bad) best = { ph, s, bad }; }
  const L3 = b64decLenient(best.s);
  const L2 = L3.split(' ').filter(w => /^\d+$/.test(w)).map(w => String.fromCharCode(+w)).join('');
  const L1 = L2.split(' ').filter(w => w).map(w => /^[01]+$/.test(w) ? String.fromCharCode(parseInt(w, 2)) : '?').join('');
  const plain = L1.split(' ').filter(w => w).map(w => { const v = parseInt(w, 36); return isNaN(v) ? '?' : String.fromCharCode(v); }).join('');
  return { scheme: 'W', phase: best.ph, badBlocks: best.bad, L5: L3.slice(0, 400), plain };
}
if (typeof module !== 'undefined') Object.assign(module.exports, { encodeW, decodeW });
