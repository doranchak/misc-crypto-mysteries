/* blind.js - a recipe-free solver for the album's ciphers.
 *
 * It is given a search space, not the answers:
 *   - text encodings: hex, Base64 (also reversed), 3-digit decimal or octal codes, string reversal;
 *   - the block ciphers of PHP's mcrypt in six modes (8-bit CFB, full-block CFB, CBC, ECB, 8-bit OFB,
 *     full-block OFB), plus RC4 and XXTEA, with two IV conventions (ASCII "0"s, zero bytes);
 *   - a short list of candidate keys: words from the game (map names, characters);
 *   - classical finishes: Bacon, ROT-n (optionally reversed), keyword substitution, and
 *     Vigenere/Beaufort/variant over a 52-letter case-sensitive alphabet on top of Base64.
 * Its only test is "does the result read as printable text?". It checks a 48-byte window that
 * starts after the first block, so the IV does not matter while searching; the IV is inferred
 * afterwards from the first block. Requires zcrypto.js (ZC). */
(function (root) {
'use strict';
const ZC = root.ZC || (typeof require !== 'undefined' && require('./zcrypto.js'));
const now = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());

const KEYS = ['Zombies', 'ZOMBIES', 'zombies', 'Zombie', 'ZOMBIE', 'zombie', 'TheGiant', 'THEGIANT', 'thegiant', 'The Giant', 'Giant',
  'Revelations', 'REVELATIONS', 'revelations', 'Treyarch', 'Primis', 'Ultimis', 'Richtofen', 'Maxis', 'Samantha', 'Monty',
  'Apothicon', 'Keepers', 'Agartha', 'Element115', '115', 'Shadowman', 'Kronorium', 'Origins', 'Dempsey'];
const ALGOS = [
  ['DES', k => ZC.DES(k)], ['Blowfish', k => ZC.Blowfish(k)], ['Blowfish-compat', k => ZC.Blowfish(k, true)],
  ['RC2', k => ZC.RC2(k)], ['XTEA', k => ZC.XTEA(k)], ['Rijndael-128', k => ZC.Rijndael(k, 16)],
  ['Rijndael-192', k => ZC.Rijndael(k, 24)], ['Rijndael-256', k => ZC.Rijndael(k, 32)], ['Serpent', k => ZC.Serpent(k)],
  ['Twofish', k => ZC.Twofish(k)], ['SAFER+', k => ZC.SaferPlus(k)], ['LOKI97', k => ZC.LOKI97(k)]];
const MODES = ['cfb8', 'ncfb', 'cbc', 'ecb', 'ofb8', 'nofb'];
const MODE_NAME = { cfb8: 'CFB-8', ncfb: 'full-block CFB', cbc: 'CBC', ecb: 'ECB', ofb8: 'OFB-8', nofb: 'full-block OFB' };
const W = 48;                                   // bytes tested per trial

/* printable: ASCII 0x20-0x7e, tab, LF, CR, NUL (padding), and the bytes of UTF-8 typographic marks (– — ‘ ’ “ ” …) */
const OK = new Uint8Array(256); for (let b = 0x20; b < 0x7f; b++) OK[b] = 1;
[0, 9, 10, 13, 0xe2, 0x80, 0x93, 0x94, 0x98, 0x99, 0x9c, 0x9d, 0xa6].forEach(b => { OK[b] = 1; });
const P_OK = Array.from(OK).filter(Boolean).length / 256;
const badFrac = b => { let n = 0; for (const x of b) if (!OK[x]) n++; return b.length ? n / b.length : 1; };

const cache = new Map();
function cipherFor(ai, key) { const id = ai + '|' + key; if (!cache.has(id)) { let c = null; try { c = ALGOS[ai][1](key); } catch (e) { c = null; } cache.set(id, c); } return cache.get(id); }
const IVS = bs => [['ASCII "0"s', ZC.asciiIV(bs)], ['zero bytes', new Uint8Array(bs)]];

/* one trial with early exit: decrypt only the bytes of the test window */
function trial(c, B, mode, iv) {
  const bs = c.bs, n = B.length;
  if ((mode === 'cbc' || mode === 'ecb') && (typeof c.dec !== 'function' || n % bs)) return null;   // not applicable
  if (mode === 'cfb8') { const s = n >= bs + 24 ? bs : 0, e = Math.min(n, s + W), reg = new Uint8Array(bs);
    for (let j = s; j < e; j++) { if (j >= bs) reg.set(B.subarray(j - bs, j)); else { reg.set(iv.subarray(j)); reg.set(B.subarray(0, j), bs - j); }
      if (!OK[B[j] ^ c.enc(reg)[0]]) return false; } return true; }
  if (mode === 'ncfb' || mode === 'cbc' || mode === 'ecb') { const b0 = mode !== 'ecb' && n >= 2 * bs + 16 ? 1 : 0; let j = b0 * bs; const e = Math.min(n, j + W);
    for (let b = b0; j < e; b++) { const C = B.subarray(b * bs, (b + 1) * bs), prev = b ? B.subarray((b - 1) * bs, b * bs) : iv;
      const k = mode === 'ncfb' ? c.enc(prev) : c.dec(C);
      for (let i = 0; i < bs && j < e; i++, j++) { const p = mode === 'ncfb' ? B[j] ^ k[i] : mode === 'cbc' ? k[i] ^ prev[i] : k[i]; if (!OK[p]) return false; } }
    return true; }
  if (mode === 'ofb8') { const reg = Uint8Array.from(iv), e = Math.min(n, W);
    for (let j = 0; j < e; j++) { const k = c.enc(reg)[0]; reg.copyWithin(0, 1); reg[bs - 1] = k; if (!OK[B[j] ^ k]) return false; } return true; }
  if (mode === 'nofb') { let reg = Uint8Array.from(iv); const e = Math.min(n, W);
    for (let j = 0; j < e; j += bs) { reg = c.enc(reg); for (let i = 0; i < bs && j + i < e; i++) if (!OK[B[j + i] ^ reg[i]]) return false; } return true; }
  return false;
}
function decryptAll(c, B, mode, iv) {
  const bs = c.bs, n = B.length, o = new Uint8Array(n);
  if (mode === 'cfb8') return ZC.cfb8Decrypt(c, B, iv);
  if (mode === 'ecb') return ZC.ecbDecrypt(c, B);
  if (mode === 'ofb8') { const reg = Uint8Array.from(iv); for (let j = 0; j < n; j++) { const k = c.enc(reg)[0]; reg.copyWithin(0, 1); reg[bs - 1] = k; o[j] = B[j] ^ k; } return o; }
  let reg = Uint8Array.from(iv);
  for (let j = 0; j < n; j += bs) { const C = B.subarray(j, j + bs);
    if (mode === 'nofb') { reg = c.enc(reg); for (let i = 0; i < C.length; i++) o[j + i] = C[i] ^ reg[i]; }
    else if (mode === 'ncfb') { const k = c.enc(reg); for (let i = 0; i < C.length; i++) o[j + i] = C[i] ^ k[i]; reg = Uint8Array.from(C); }
    else if (mode === 'cbc') { const k = c.dec(C); for (let i = 0; i < C.length; i++) o[j + i] = k[i] ^ reg[i]; reg = Uint8Array.from(C); } }
  return o;
}

/* every (algorithm, mode, key, IV) in the space against one byte string */
function searchModern(B) {
  const t0 = now(); let trials = 0; const hits = [];
  for (const key of KEYS) {
    // stream cipher and whole-message block cipher first (no mode, no IV)
    trials++; { const o = ZC.RC4(key, B.subarray(0, Math.min(B.length, W))); if (badFrac(o) === 0) hits.push({ algo: 'RC4', key, mode: '', out: ZC.RC4(key, B) }); }
    if (B.length >= 8 && B.length % 4 === 0) { trials++; const o = ZC.xxtea(key).dec(B); if (badFrac(o.subarray(0, W)) === 0 && badFrac(o) < 0.02) hits.push({ algo: 'XXTEA', key, mode: '', out: o }); }
    for (let ai = 0; ai < ALGOS.length; ai++) { const c = cipherFor(ai, key); if (!c) continue;
      for (const mode of MODES) {
        const ivList = mode === 'ofb8' || mode === 'nofb' ? IVS(c.bs) : [IVS(c.bs)[0]];   // CFB/CBC windows skip the IV-dependent first block
        for (const [ivName, iv] of ivList) { const r = trial(c, B, mode, iv); if (r === null) continue; trials++; if (!r) continue;
          // infer the IV from the first block: the convention under which the whole start is printable
          let best = { ivName: 'unknown (first block garbled under both)', out: decryptAll(c, B, mode, iv) };
          for (const [nm, v] of IVS(c.bs)) { const o = decryptAll(c, B, mode, v); if (badFrac(o.subarray(0, Math.min(o.length, 2 * c.bs))) === 0) { best = { ivName: nm, out: o }; break; } }
          if (mode === 'ecb') best.ivName = '';
          hits.push({ algo: ALGOS[ai][0], key, mode, iv: best.ivName, out: best.out }); } } } }
  return { trials, hits, ms: now() - t0 };
}

/* ------------------------------------------------------------ text layers */
const UP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', LO = 'abcdefghijklmnopqrstuvwxyz';
const TD = typeof TextDecoder !== 'undefined' ? new TextDecoder('utf-8') : null;
function bytesToText(B) {           // printable bytes -> string; null if it does not look like text
  let n = B.length; while (n && B[n - 1] === 0) n--; const b = B.subarray(0, n);
  if (!b.length || badFrac(b) > 0.1) return null;
  return TD ? TD.decode(b) : ZC.latin1(b);
}
const MARK = ZC.utf8(' ⟦damaged⟧ ');
function b64tol(s) {               // Base64 with damaged stretches: decode each clean run at its best alignment
  const runs = s.split(/[^A-Za-z0-9+/=]+/).filter(Boolean);
  if (runs.length === 1) return ZC.unb64(s);
  const parts = [];
  runs.forEach((r, i) => {
    if (i === 0) { parts.push(ZC.unb64(r.slice(0, r.length - r.length % 4))); return; }
    if (r.length < 8) return;
    let best = null; for (let k = 0; k < 4; k++) { const b = ZC.unb64(r.slice(k)); const sc = badFrac(b); if (!best || sc < best.sc) best = { sc, b }; }
    parts.push(MARK, best.b);
  });
  return ZC.concat(...parts);
}
function decodings(t) {
  const s = t.trim(), flat = s.replace(/\s+/g, ''), toks = s.split(/\s+/), out = [];
  if (toks.length > 4 && toks.every(x => /^\d{3}$/.test(x))) {
    if (toks.every(x => +x < 256)) out.push({ name: '3-digit decimal codes → characters', bytes: Uint8Array.from(toks, x => parseInt(x, 10)) });
    if (toks.every(x => /^[0-7]{3}$/.test(x))) out.push({ name: '3-digit octal codes → characters', bytes: Uint8Array.from(toks, x => parseInt(x, 8)) });
    return out;
  }
  const nonhex = flat.replace(/[0-9a-fA-F]/g, '').length;
  if (flat.length >= 16 && nonhex <= flat.length * 0.01 && /[0-9]/.test(flat) && new Set(flat.toLowerCase()).size >= 4) { const h = flat.replace(/[^0-9a-fA-F]/g, '');
    out.push({ name: 'hex → bytes' + (nonhex ? ' (' + nonhex + ' stray non-hex character' + (nonhex > 1 ? 's' : '') + ' dropped)' : ''), bytes: ZC.unhex(h), src: h, kind: 'hex' });
    return out; }
  const nonb64 = flat.replace(/[A-Za-z0-9+/=]/g, '').length;
  if (flat.length >= 16 && nonb64 <= flat.length * 0.06 && /[A-Z]/.test(flat) && /[a-z]/.test(flat) && (s.match(/ /g) || []).length <= s.length * 0.01) {
    if (/^=/.test(flat)) out.push({ name: 'reverse (the “=” padding is at the front), Base64 → bytes', bytes: b64tol(ZC.reverse(flat)), src: ZC.reverse(flat), kind: 'b64' });
    else out.push({ name: 'Base64 → bytes' + (nonb64 ? ' (damaged stretches decoded around)' : ''), bytes: b64tol(flat), src: flat, kind: 'b64' });
  }
  return out;
}
/* common English words: the order-aware half of the English test (letter frequencies alone cannot tell text from reversed text) */
const WORDS = new Set(('the of and to a in is it you that he was for on are with as i his they be at one have this from or had by not but ' +
  'what some we can out other were all there when up use your how said an each she which do their time if will way about many then them ' +
  'would write like so these her long make thing see him two has look more day could go come did no most my over know than call first who ' +
  'may down side been now find any new work part take get place made live where after back little only round man year came show every good ' +
  'me give our under name very through just form much great think say help low line before turn cause same mean differ move right boy old ' +
  'too does tell set three want well also small end put home read hand large add even here must big high such why ask men went light kind ' +
  'off need house try us again near should still between never last let thought under left while along might close something seem next ' +
  'life always those both together often once later until children feel world worlds love am our us everything nothing').split(' '));
const wordFrac = t => { const w = t.toLowerCase().match(/[a-z]+/g) || []; return w.length ? w.filter(x => WORDS.has(x)).length / w.length : 0; };
function isEnglish(t) {
  const s = t.toLowerCase(), kept = s.replace(/[^a-z ,.'’\-\n]/g, '');
  if (kept.length < 20 || kept.length / s.length < 0.85 || (s.match(/ /g) || []).length < 3) return false;
  if (new Set(kept.replace(/[^a-z]/g, '')).size < 12) return false;
  return ZC.englishScore(kept) >= 1.3 && wordFrac(s) >= 0.3;
}
const keyed = k => { const o = []; for (const c of (k.toLowerCase() + LO)) if (LO.includes(c) && !o.includes(c)) o.push(c); return o.join(''); };
function classicalFinish(t) {
  const s = t.replace(/\s+$/, '');
  const ab = s.replace(/\s/g, ''), nAB = (ab.match(/[AB]/g) || []).length;
  if (ab.length > 20 && nAB >= ab.length * 0.98) { const clean = s.replace(/[^AB ]/g, ' ').trim().split(/\s+/).filter(w => w.length % 5 === 0).join(' ');
    const p = ZC.baconDecode(clean) + (nAB < ab.length ? ' ⟦damaged⟧' : ''); return { op: 'Bacon (A/B groups of 5, 26-letter)', text: p, tried: 1 }; }
  let best = null, tried = 0;
  const consider = (op, text) => { tried++; const sc = wordFrac(text) * 10 + ZC.englishScore(text.toLowerCase()); if (!best || sc > best.sc) best = { op, text, sc }; };
  for (const rev of [false, true]) { const b = rev ? ZC.reverse(s) : s, R = rev ? 'reverse, ' : '';
    for (let n = rev ? 0 : 1; n < 26; n++) consider(R + (n ? 'ROT −' + n : 'nothing else'), ZC.rot(b, -n));
    for (const k of new Set(KEYS.map(keyed))) { consider(R + 'keyword substitution (' + k.toUpperCase() + ')', ZC.substitute(b.toLowerCase(), Array.from(LO, c => LO[k.indexOf(c)]).join('')));
      consider(R + 'keyword substitution, other direction (' + k.toUpperCase() + ')', ZC.substitute(b.toLowerCase(), k)); } }
  return best && isEnglish(best.text) ? { op: best.op, text: best.text, tried } : { op: null, tried };
}
/* Vigenere family over a 52-letter alphabet; digits, + and / pass through without using a key letter */
function vig52(s, key, alpha, kind) {
  if (kind === 'Beaufort') return ZC.beaufort(s, key, alpha);
  const K = Array.from(key).filter(c => alpha.includes(c)).map(c => alpha.indexOf(c)); let j = 0, o = '';
  for (const c of s) { const i = alpha.indexOf(c); if (i < 0) { o += c; continue; } const k = K[j++ % K.length];
    o += alpha[((kind === 'Vigenère' ? i - k : i + k) % 52 + 52) % 52]; }
  return o;
}
function classicalThenModern(flat) {
  let trials = 0;
  for (const alpha of [UP + LO, LO + UP]) for (const kind of ['Vigenère', 'Beaufort', 'variant Beaufort']) for (const key of KEYS) {
    const t2 = vig52(flat, key, alpha, kind), r = searchModern(ZC.unb64(t2)); trials += r.trials;
    if (r.hits.length) return { trials, op: kind + ' with key “' + key + '” over ' + (alpha[0] === 'A' ? 'A–Z a–z' : 'a–z A–Z') + ', then Base64 → bytes', hit: r.hits[0] };
  }
  return { trials, hit: null };
}
const hitName = h => h.algo + (h.mode ? ' ' + MODE_NAME[h.mode] : '') + ', key “' + h.key + '”' + (h.iv ? ', IV ' + h.iv : '');

/* peel layers until English (or stuck) */
function solve(text, opts = {}) {
  const t0 = now(), path = []; let t = text, trials = 0, damaged = false;
  for (let depth = 0; depth < 12 && !isEnglish(t); depth++) {
    let moved = false;
    for (const d of decodings(t)) {
      const txt = bytesToText(d.bytes);
      if (txt !== null) { path.push({ op: d.name, out: txt }); t = txt; moved = true; break; }
      const variants = [['', d.bytes]]; if (d.kind === 'hex') variants.push(['reversed', ZC.unhex(ZC.reverse(d.src))]);
      for (const [how, bytes] of variants) {
        const r = searchModern(bytes); trials += r.trials;
        if (r.hits.length) { const h = r.hits[0], out = bytesToText(h.out) || ZC.latin1(h.out);
          path.push({ op: (how ? 'reverse the hex string, ' : '') + d.name, out: null });
          path.push({ op: hitName(h), out, trials: r.trials, hits: r.hits.length, modern: true }); t = out; moved = true; break; }
      }
      if (moved) break;
      if (d.kind === 'b64' && opts.classicalOnTop !== false) { const r = classicalThenModern(d.src); trials += r.trials;
        if (r.hit) { const out = bytesToText(r.hit.out) || ZC.latin1(r.hit.out); path.push({ op: r.op, out: null }); path.push({ op: hitName(r.hit), out, trials: r.trials, hits: 1, modern: true }); t = out; moved = true; break; } }
    }
    if (!moved) break;
  }
  if (!isEnglish(t)) { const f = classicalFinish(t); trials += f.tried; if (f.op) { path.push({ op: f.op, out: f.text }); t = f.text; } }
  if (/⟦damaged⟧|�/.test(t) || path.some(p => /damaged/.test(p.op))) damaged = true;
  return { ok: isEnglish(t), damaged, path, text: t, trials, ms: Math.round(now() - t0) };
}

const API = { KEYS, ALGOS: ALGOS.map(a => a[0]), MODES: MODES.map(m => MODE_NAME[m]), W, P_OK, searchModern, solve, isEnglish, decodings, classicalFinish };
if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.ZBLIND = API;
})(typeof window !== 'undefined' ? window : globalThis);
