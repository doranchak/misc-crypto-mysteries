// Minimal version-1 (21x21) QR toolkit: function patterns, format words,
// masks, data order, Reed-Solomon encode/correct, byte/alnum/numeric decode,
// byte-mode encode.  Used by the report page and tested with node.
const QR = (() => {
  const N = 21;
  const EXP = new Array(512).fill(0), LOG = new Array(256).fill(0);
  { let x = 1; for (let i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 0x100) x ^= 0x11D; } for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255]; }
  const gmul = (a, b) => (a && b) ? EXP[LOG[a] + LOG[b]] : 0;
  const ginv = a => EXP[255 - LOG[a]];
  const gpow = (a, n) => n === 0 ? 1 : (a === 0 ? 0 : EXP[(LOG[a] * n) % 255]);
  const peval = (p, x) => { let y = 0; for (const c of p) y = gmul(y, x) ^ c; return y; };
  const syndromes = (cw, n) => { const s = []; for (let i = 0; i < n; i++) s.push(peval(cw, EXP[i])); return s; };
  function rsGen(n) { let g = [1]; for (let i = 0; i < n; i++) { const r = new Array(g.length + 1).fill(0); g.forEach((a, j) => { r[j] ^= a; r[j + 1] ^= gmul(a, EXP[i]); }); g = r; } return g; }
  function rsEncode(data, n) {
    const g = rsGen(n), msg = data.concat(new Array(n).fill(0));
    for (let i = 0; i < data.length; i++) { const c = msg[i]; if (c) for (let j = 1; j < g.length; j++) msg[i + j] ^= gmul(g[j], c); }
    return data.concat(msg.slice(data.length));
  }
  function rsCorrect(cw, nsym) {
    const synd = syndromes(cw, nsym);
    if (!synd.some(v => v)) return { fixed: cw.slice(), pos: [] };
    const S = [0].concat(synd);
    let errLoc = [1], oldLoc = [1];
    for (let i = 0; i < nsym; i++) {
      const k = i + 1; let delta = S[k];
      for (let j = 1; j < errLoc.length; j++) delta ^= gmul(errLoc[errLoc.length - 1 - j], S[k - j]);
      oldLoc = oldLoc.concat([0]);
      if (delta) {
        if (oldLoc.length > errLoc.length) { const nl = oldLoc.map(c => gmul(c, delta)); oldLoc = errLoc.map(c => gmul(c, ginv(delta))); errLoc = nl; }
        const sc = oldLoc.map(c => gmul(c, delta)), w = Math.max(errLoc.length, sc.length);
        const a = new Array(w - errLoc.length).fill(0).concat(errLoc), b = new Array(w - sc.length).fill(0).concat(sc);
        errLoc = a.map((x, i2) => x ^ b[i2]);
      }
    }
    while (errLoc.length && errLoc[0] === 0) errLoc.shift();
    const nerr = errLoc.length - 1, n = cw.length;
    if (nerr < 1 || 2 * nerr > nsym) return null;
    let pos = [];
    for (const poly of [errLoc, errLoc.slice().reverse()]) {
      const cand = []; for (let p = 0; p < n; p++) if (peval(poly, gpow(2, (255 - (n - 1 - p)) % 255)) === 0) cand.push(p);
      if (cand.length === nerr) { pos = cand; break; }
    }
    if (pos.length !== nerr) return null;
    const xs = pos.map(p => gpow(2, n - 1 - p)), m = xs.length;
    const rows = []; for (let i = 0; i < nsym; i++) rows.push(xs.map(x => gpow(x, i)).concat([synd[i]]));
    let r = 0;
    for (let c = 0; c < m; c++) {
      let piv = -1; for (let i = r; i < nsym; i++) if (rows[i][c]) { piv = i; break; }
      if (piv < 0) return null;
      [rows[r], rows[piv]] = [rows[piv], rows[r]];
      const inv = ginv(rows[r][c]); rows[r] = rows[r].map(v => gmul(v, inv));
      for (let i = 0; i < nsym; i++) if (i !== r && rows[i][c]) { const f = rows[i][c]; rows[i] = rows[i].map((v, j) => v ^ gmul(f, rows[r][j])); }
      r++;
    }
    const fixed = cw.slice(); pos.forEach((p, i) => { fixed[p] ^= rows[i][m]; });
    if (syndromes(fixed, nsym).some(v => v)) return null;
    return { fixed, pos };
  }
  const EC_BITS = { L: 1, M: 0, Q: 3, H: 2 };
  const EC_V1 = { L: [19, 7], M: [16, 10], Q: [13, 13], H: [9, 17] };
  function formatWord(ec, mask) {
    const d = (EC_BITS[ec] << 3) | mask; let v = d << 10;
    for (let i = 14; i >= 10; i--) if (v & (1 << i)) v ^= 0b10100110111 << (i - 10);
    return ((d << 10) | v) ^ 0b101010000010010;
  }
  const FMT1 = [[0,8],[1,8],[2,8],[3,8],[4,8],[5,8],[7,8],[8,8],[8,7],[8,5],[8,4],[8,3],[8,2],[8,1],[8,0]];
  const FMT2 = [[8,20],[8,19],[8,18],[8,17],[8,16],[8,15],[8,14],[8,13],[14,8],[15,8],[16,8],[17,8],[18,8],[19,8],[20,8]];
  function functionCells() {
    const f = new Map();
    for (const [r0, c0] of [[0,0],[0,14],[14,0]]) for (let r = -1; r < 8; r++) for (let c = -1; c < 8; c++) {
      const rr = r0 + r, cc = c0 + c; if (rr < 0 || cc < 0 || rr >= N || cc >= N) continue;
      const inside = r >= 0 && r <= 6 && c >= 0 && c <= 6;
      const ring = inside && (r === 0 || r === 6 || c === 0 || c === 6), core = r >= 2 && r <= 4 && c >= 2 && c <= 4;
      f.set(rr * N + cc, (ring || core) ? 1 : 0);
    }
    for (let i = 8; i <= 12; i++) { f.set(6 * N + i, i % 2 ? 0 : 1); f.set(i * N + 6, i % 2 ? 0 : 1); }
    f.set(13 * N + 8, 1);
    return f;
  }
  const MASKS = [
    (r, c) => (r + c) % 2 === 0, (r, c) => r % 2 === 0, (r, c) => c % 3 === 0, (r, c) => (r + c) % 3 === 0,
    (r, c) => (Math.floor(r / 2) + Math.floor(c / 3)) % 2 === 0, (r, c) => (r * c) % 2 + (r * c) % 3 === 0,
    (r, c) => ((r * c) % 2 + (r * c) % 3) % 2 === 0, (r, c) => ((r + c) % 2 + (r * c) % 3) % 2 === 0];
  const FUNC = functionCells();
  const RESERVED = new Set(FUNC.keys()); for (const [r, c] of FMT1.concat(FMT2)) RESERVED.add(r * N + c);
  const ORDER = (() => { const o = []; let c = N - 1, up = true;
    while (c > 0) { if (c === 6) c--; for (let k = 0; k < N; k++) { const r = up ? N - 1 - k : k; for (const cc of [c, c - 1]) if (!RESERVED.has(r * N + cc)) o.push([r, cc]); } up = !up; c -= 2; }
    return o; })();
  function decodeBits(bits, ndata) {
    let pos = 0; const take = n => { let v = 0; for (let i = 0; i < n; i++) v = (v << 1) | (bits[pos++] || 0); return v; };
    const AN = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'; let out = ''; const segs = [];
    while (pos + 4 <= ndata * 8) {
      const mode = take(4); if (mode === 0) break;
      if (mode === 4) { const n = take(8); const b = []; for (let i = 0; i < n; i++) b.push(take(8)); const s = new TextDecoder('utf-8').decode(new Uint8Array(b)); out += s; segs.push('byte(' + n + ')'); }
      else if (mode === 2) { const n = take(9); let s = ''; for (let i = 0; i < Math.floor(n / 2); i++) { const v = take(11); s += AN[Math.floor(v / 45)] + AN[v % 45]; } if (n % 2) s += AN[take(6)]; out += s; segs.push('alnum(' + n + ')'); }
      else if (mode === 1) { const n = take(10); let s = ''; for (let i = 0; i < Math.floor(n / 3); i++) s += String(take(10)).padStart(3, '0'); if (n % 3 === 2) s += String(take(7)).padStart(2, '0'); else if (n % 3 === 1) s += String(take(4)); out += s; segs.push('numeric(' + n + ')'); }
      else { segs.push('mode ' + mode + '?'); break; }
    }
    return { text: out, segs };
  }
  function read(grid) {
    // format: nearest valid word over both copies
    let best = null;
    for (const ec of ['L','M','Q','H']) for (let mask = 0; mask < 8; mask++) {
      const w = formatWord(ec, mask); let d = 0;
      for (let i = 0; i < 15; i++) { const b = (w >> i) & 1; for (const [r, c] of [FMT1[i], FMT2[i]]) if (grid[r][c] !== b) d++; }
      if (!best || d < best.d) best = { ec, mask, d, w };
    }
    const [nd, ne] = EC_V1[best.ec];
    const bits = ORDER.map(([r, c]) => grid[r][c] ^ (MASKS[best.mask](r, c) ? 1 : 0));
    const cw = []; for (let i = 0; i < 26; i++) { let v = 0; for (let j = 0; j < 8; j++) v = (v << 1) | bits[i * 8 + j]; cw.push(v); }
    const raw = decodeBits(bits, nd);
    const syn = syndromes(cw, ne);
    const cor = rsCorrect(cw, ne);
    const res = { ec: best.ec, mask: best.mask, formatErrors: best.d, codewords: cw, syndromes: syn, raw: raw.text, ok: !!cor };
    if (cor) {
      const fb = []; cor.fixed.forEach(v => { for (let j = 7; j >= 0; j--) fb.push((v >> j) & 1); });
      const dec = decodeBits(fb, nd);
      res.text = dec.text; res.segs = dec.segs; res.errorCodewords = cor.pos;
      res.flipped = []; ORDER.forEach(([r, c], k) => { const v = fb[k] ^ (MASKS[best.mask](r, c) ? 1 : 0); if (v !== grid[r][c]) res.flipped.push([r, c]); });
    }
    return res;
  }
  function encode(text, ec, mask) {
    const bytes = Array.from(new TextEncoder().encode(text)), [nd, ne] = EC_V1[ec];
    const bits = []; const put = (v, n) => { for (let i = n - 1; i >= 0; i--) bits.push((v >> i) & 1); };
    put(4, 4); put(bytes.length, 8); bytes.forEach(b => put(b, 8));
    if (bits.length > nd * 8) throw new Error('too long for version 1-' + ec + ' (max ' + (nd - 2) + ' bytes)');
    for (let i = 0; i < 4 && bits.length < nd * 8; i++) bits.push(0);
    while (bits.length % 8) bits.push(0);
    const data = []; for (let i = 0; i < bits.length; i += 8) { let v = 0; for (let j = 0; j < 8; j++) v = (v << 1) | bits[i + j]; data.push(v); }
    for (let p = 0; data.length < nd; p++) data.push(p % 2 ? 17 : 236);
    const cw = rsEncode(data, ne);
    const g = Array.from({ length: N }, () => new Array(N).fill(0));
    for (const [k, v] of FUNC) g[Math.floor(k / N)][k % N] = v;
    const w = formatWord(ec, mask);
    for (let i = 0; i < 15; i++) for (const [r, c] of [FMT1[i], FMT2[i]]) g[r][c] = (w >> i) & 1;
    const cb = []; cw.forEach(v => { for (let j = 7; j >= 0; j--) cb.push((v >> j) & 1); });
    ORDER.forEach(([r, c], k) => { g[r][c] = cb[k] ^ (MASKS[mask](r, c) ? 1 : 0); });
    return g;
  }
  return { N, FUNC, FMT1, FMT2, RESERVED, ORDER, MASKS, formatWord, read, encode, rsCorrect, syndromes };
})();
if (typeof module !== 'undefined') module.exports = QR;
