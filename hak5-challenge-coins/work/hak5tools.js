/* Hak5 challenge coins: encoders/decoders used by index.html (also runs under node for testing).
   - MD5, AES-128/192/256 block cipher (pure JS, no WebCrypto, so it works from file://)
   - OpenSSL "Salted__" AES-CBC with EVP_BytesToKey(MD5, 1 round)  (openssl enc -aes-256-cbc -md md5 -k PASS -base64)
   - WEP 64-bit (Neesus Datacom passphrase generator) and WEP 128-bit (MD5 of passphrase repeated to 64 bytes)
   - Digit-pair mod-26 one-time pad (the Hack Across America ZIP-code pad)
   - Sexagesimal helpers for the Babylonian numerals */
(function (root) {
  'use strict';
  const enc = (s) => Array.from(new TextEncoder().encode(s));
  const dec = (b) => new TextDecoder('utf-8', { fatal: false }).decode(new Uint8Array(b));
  const hex = (b) => Array.from(b, (x) => x.toString(16).padStart(2, '0')).join('');
  const unhex = (h) => { h = h.replace(/[^0-9a-f]/gi, ''); const o = []; for (let i = 0; i + 1 < h.length; i += 2) o.push(parseInt(h.substr(i, 2), 16)); return o; };

  /* ---------- MD5 ---------- */
  function md5(bytes) {
    const K = [], R = [7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21];
    for (let i = 0; i < 64; i++) K[i] = Math.floor(Math.abs(Math.sin(i + 1)) * 4294967296) >>> 0;
    const m = bytes.slice(), bitLen = bytes.length * 8;
    m.push(0x80); while (m.length % 64 !== 56) m.push(0);
    for (let i = 0; i < 8; i++) m.push(i < 4 ? (bitLen >>> (8 * i)) & 0xff : Math.floor(bitLen / 2 ** (8 * i)) & 0xff);
    let a0 = 0x67452301, b0 = 0xefcdab89, c0 = 0x98badcfe, d0 = 0x10325476;
    for (let off = 0; off < m.length; off += 64) {
      const M = []; for (let i = 0; i < 16; i++) M[i] = m[off + 4 * i] | (m[off + 4 * i + 1] << 8) | (m[off + 4 * i + 2] << 16) | (m[off + 4 * i + 3] << 24);
      let A = a0, B = b0, C = c0, D = d0;
      for (let i = 0; i < 64; i++) {
        let F, g;
        if (i < 16) { F = (B & C) | (~B & D); g = i; }
        else if (i < 32) { F = (D & B) | (~D & C); g = (5 * i + 1) % 16; }
        else if (i < 48) { F = B ^ C ^ D; g = (3 * i + 5) % 16; }
        else { F = C ^ (B | ~D); g = (7 * i) % 16; }
        F = (F + A + K[i] + M[g]) | 0;
        const s = R[(i >> 4) * 4 + (i % 4)];
        A = D; D = C; C = B; B = (B + ((F << s) | (F >>> (32 - s)))) | 0;
      }
      a0 = (a0 + A) | 0; b0 = (b0 + B) | 0; c0 = (c0 + C) | 0; d0 = (d0 + D) | 0;
    }
    const out = []; for (const v of [a0, b0, c0, d0]) for (let i = 0; i < 4; i++) out.push((v >>> (8 * i)) & 0xff);
    return out;
  }

  /* ---------- AES ---------- */
  const S = new Array(256), Si = new Array(256);
  (function () {
    let p = 1, q = 1; const rotl = (x, n) => ((x << n) | (x >> (8 - n))) & 0xff;
    do {
      p = (p ^ (p << 1) ^ (p & 0x80 ? 0x1b : 0)) & 0xff;
      q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xff; if (q & 0x80) q ^= 0x09;
      const x = q ^ rotl(q, 1) ^ rotl(q, 2) ^ rotl(q, 3) ^ rotl(q, 4) ^ 0x63;
      S[p] = x; Si[x] = p;
    } while (p !== 1);
    S[0] = 0x63; Si[0x63] = 0;
  })();
  const xt = (a) => ((a << 1) ^ (a & 0x80 ? 0x1b : 0)) & 0xff;
  const mul = (a, b) => { let r = 0; while (b) { if (b & 1) r ^= a; a = xt(a); b >>= 1; } return r; };
  function expand(key) {
    const Nk = key.length / 4, Nr = Nk + 6, w = [];
    for (let i = 0; i < Nk; i++) w.push(key.slice(4 * i, 4 * i + 4));
    let rc = 1;
    for (let i = Nk; i < 4 * (Nr + 1); i++) {
      let t = w[i - 1].slice();
      if (i % Nk === 0) { t = [S[t[1]] ^ rc, S[t[2]], S[t[3]], S[t[0]]]; rc = xt(rc); }
      else if (Nk > 6 && i % Nk === 4) t = t.map((b) => S[b]);
      w.push(w[i - Nk].map((b, j) => b ^ t[j]));
    }
    return { w, Nr };
  }
  const ark = (s, w, r) => { for (let c = 0; c < 4; c++) for (let j = 0; j < 4; j++) s[4 * c + j] ^= w[4 * r + c][j]; };
  function encBlock(ks, blk) {
    let s = blk.slice(); ark(s, ks.w, 0);
    for (let r = 1; r <= ks.Nr; r++) {
      s = s.map((b) => S[b]);
      const t = s.slice(); for (let c = 0; c < 4; c++) for (let j = 0; j < 4; j++) s[j + 4 * c] = t[j + 4 * ((c + j) % 4)];
      if (r < ks.Nr) for (let c = 0; c < 4; c++) {
        const [a0, a1, a2, a3] = s.slice(4 * c, 4 * c + 4);
        s[4 * c] = xt(a0) ^ (xt(a1) ^ a1) ^ a2 ^ a3; s[4 * c + 1] = a0 ^ xt(a1) ^ (xt(a2) ^ a2) ^ a3;
        s[4 * c + 2] = a0 ^ a1 ^ xt(a2) ^ (xt(a3) ^ a3); s[4 * c + 3] = (xt(a0) ^ a0) ^ a1 ^ a2 ^ xt(a3);
      }
      ark(s, ks.w, r);
    }
    return s;
  }
  function decBlock(ks, blk) {
    let s = blk.slice(); ark(s, ks.w, ks.Nr);
    for (let r = ks.Nr - 1; r >= 0; r--) {
      const t = s.slice(); for (let c = 0; c < 4; c++) for (let j = 0; j < 4; j++) s[j + 4 * ((c + j) % 4)] = t[j + 4 * c];
      s = s.map((b) => Si[b]); ark(s, ks.w, r);
      if (r > 0) for (let c = 0; c < 4; c++) {
        const [a0, a1, a2, a3] = s.slice(4 * c, 4 * c + 4);
        s[4 * c] = mul(a0, 14) ^ mul(a1, 11) ^ mul(a2, 13) ^ mul(a3, 9); s[4 * c + 1] = mul(a0, 9) ^ mul(a1, 14) ^ mul(a2, 11) ^ mul(a3, 13);
        s[4 * c + 2] = mul(a0, 13) ^ mul(a1, 9) ^ mul(a2, 14) ^ mul(a3, 11); s[4 * c + 3] = mul(a0, 11) ^ mul(a1, 13) ^ mul(a2, 9) ^ mul(a3, 14);
      }
    }
    return s;
  }

  /* ---------- OpenSSL enc ---------- */
  function evp(pass, salt, klen = 32, ivlen = 16) {
    let d = [], prev = [];
    while (d.length < klen + ivlen) { prev = md5(prev.concat(pass, salt)); d = d.concat(prev); }
    return { key: d.slice(0, klen), iv: d.slice(klen, klen + ivlen) };
  }
  const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
  function b64dec(s) {
    s = s.replace(/[^A-Za-z0-9+/]/g, ''); let bits = '';
    for (const c of s) bits += B64.indexOf(c).toString(2).padStart(6, '0');
    const o = []; for (let i = 0; i + 8 <= bits.length; i += 8) o.push(parseInt(bits.substr(i, 8), 2)); return o;
  }
  function b64enc(b) {
    let bits = b.map((x) => x.toString(2).padStart(8, '0')).join(''), o = '';
    while (bits.length % 6) bits += '0';
    for (let i = 0; i < bits.length; i += 6) o += B64[parseInt(bits.substr(i, 6), 2)];
    while (o.length % 4) o += '='; return o;
  }
  /* returns {ok, text, bytes, salt, key, iv, padOk, note} */
  function opensslDecrypt(b64, pass, bits = 256) {
    const raw = b64dec(b64);
    if (dec(raw.slice(0, 8)) !== 'Salted__') return { ok: false, note: 'ciphertext does not start with Salted__ (U2FsdGVkX1...)' };
    const salt = raw.slice(8, 16), ct = raw.slice(16);
    if (ct.length === 0 || ct.length % 16) return { ok: false, note: `ciphertext is ${ct.length} bytes, not a whole number of 16-byte blocks` };
    const { key, iv } = evp(enc(pass), salt, bits / 8, 16), ks = expand(key);
    let prev = iv, out = [];
    for (let i = 0; i < ct.length; i += 16) { const c = ct.slice(i, i + 16); out = out.concat(decBlock(ks, c).map((b, j) => b ^ prev[j])); prev = c; }
    const n = out[out.length - 1], padOk = n >= 1 && n <= 16 && out.slice(-n).every((b) => b === n);
    const body = padOk ? out.slice(0, -n) : out;
    return { ok: padOk, text: dec(body), bytes: body, salt, key, iv, padOk, note: padOk ? '' : 'bad PKCS#7 padding: wrong key or misread ciphertext' };
  }
  function opensslEncrypt(text, pass, saltHex, bits = 256) {
    const salt = saltHex ? unhex(saltHex) : Array.from({ length: 8 }, () => Math.floor(Math.random() * 256));
    const { key, iv } = evp(enc(pass), salt, bits / 8, 16), ks = expand(key);
    const p = enc(text), n = 16 - (p.length % 16); for (let i = 0; i < n; i++) p.push(n);
    let prev = iv, out = [];
    for (let i = 0; i < p.length; i += 16) { prev = encBlock(ks, p.slice(i, i + 16).map((b, j) => b ^ prev[j])); out = out.concat(prev); }
    return b64enc(enc('Salted__').concat(salt, out));
  }

  /* ---------- WEP passphrase key generators ---------- */
  function wep64(pass) {
    const p = enc(pass), seed = [0, 0, 0, 0];
    p.forEach((c, i) => { seed[i % 4] ^= c; });
    let x = (seed[0] | (seed[1] << 8) | (seed[2] << 16) | (seed[3] << 24)) >>> 0;
    const out = [];
    for (let i = 0; i < 20; i++) { x = (x * 0x343fd + 0x269ec3) % 4294967296; out.push(Math.floor(x / 65536) & 0xff); }
    return [0, 1, 2, 3].map((k) => hex(out.slice(5 * k, 5 * k + 5)).toUpperCase());
  }
  function wep128(pass) {
    const p = enc(pass); if (!p.length) return '';
    const b = []; while (b.length < 64) b.push(p[b.length % p.length]);
    return hex(md5(b).slice(0, 13)).toUpperCase();
  }

  /* ---------- digit-pair mod-26 pad ---------- */
  function padFromDigits(d) {
    d = d.replace(/\D/g, ''); const pairs = [];
    for (let i = 0; i + 1 < d.length; i += 2) pairs.push({ pair: d.substr(i, 2), shift: +d.substr(i, 2) % 26, at: i });
    return pairs;
  }
  /* sign +1 encrypts (C = P + K), -1 decrypts. Non-letters pass through and use no key. */
  function padApply(text, digits, sign) {
    const pad = padFromDigits(digits); if (!pad.length) return { out: text, steps: [] };
    let j = 0, out = ''; const steps = [];
    for (const ch of text) {
      const u = ch.toUpperCase();
      if (u >= 'A' && u <= 'Z') {
        const k = pad[j % pad.length], r = String.fromCharCode(((u.charCodeAt(0) - 65 + sign * k.shift) % 26 + 26) % 26 + 65);
        steps.push({ inp: u, pair: k.pair, shift: k.shift, out: r, idx: j % pad.length }); out += r; j++;
      } else out += ch;
    }
    return { out, steps };
  }

  /* ---------- sexagesimal ---------- */
  const dmsToDec = (d, m, s, neg) => (neg ? -1 : 1) * (Math.abs(d) + m / 60 + s / 3600);
  const sexDigits = (n) => ({ tens: Math.floor(n / 10), units: n % 10 }); /* one base-60 digit, 0..59 */

  const api = { md5, hex, unhex, enc, dec, expand, encBlock, decBlock, evp, b64dec, b64enc, opensslDecrypt, opensslEncrypt, wep64, wep128, padFromDigits, padApply, dmsToDec, sexDigits };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Hak5 = api;
})(typeof window !== 'undefined' ? window : globalThis);
