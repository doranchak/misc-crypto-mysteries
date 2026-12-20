// ---- pure-JS SHA-256 (works on file:// too) ----
const SHA_K = new Uint32Array([0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]);
function sha256(bytes){
  const l = bytes.length, nb = ((l + 9 + 63) >> 6) << 6, m = new Uint8Array(nb);
  m.set(bytes); m[l] = 0x80; const bl = l * 8;
  m[nb-4] = bl >>> 24; m[nb-3] = bl >>> 16; m[nb-2] = bl >>> 8; m[nb-1] = bl; m[nb-5] = Math.floor(bl / 2**32);
  const h = new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]), w = new Uint32Array(64);
  const r = (x, n) => (x >>> n) | (x << (32 - n));
  for (let o = 0; o < nb; o += 64) {
    for (let i = 0; i < 16; i++) w[i] = (m[o+4*i] << 24) | (m[o+4*i+1] << 16) | (m[o+4*i+2] << 8) | m[o+4*i+3];
    for (let i = 16; i < 64; i++) {
      const s0 = r(w[i-15],7) ^ r(w[i-15],18) ^ (w[i-15] >>> 3), s1 = r(w[i-2],17) ^ r(w[i-2],19) ^ (w[i-2] >>> 10);
      w[i] = (w[i-16] + s0 + w[i-7] + s1) | 0;
    }
    let [a,b,c,d,e,f,g,hh] = h;
    for (let i = 0; i < 64; i++) {
      const t1 = (hh + (r(e,6) ^ r(e,11) ^ r(e,25)) + ((e & f) ^ (~e & g)) + SHA_K[i] + w[i]) | 0;
      const t2 = ((r(a,2) ^ r(a,13) ^ r(a,22)) + ((a & b) ^ (a & c) ^ (b & c))) | 0;
      hh = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
    }
    h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
  }
  return Array.from(h, x => x.toString(16).padStart(8, '0')).join('');
}
const ascii = s => Uint8Array.from(s, ch => ch.charCodeAt(0) & 0xff);
const sealBytes = b => sha256(b).slice(0, 32).toUpperCase();
const sealText = s => sealBytes(ascii(s));
const popc = x => { let c = 0; while (x) { c += x & 1; x >>>= 1; } return c; };

// ---- entry A: the print ----
const NX = 48, NY = 16, L3 = 768, T = 256;
function paneBits(idx){ return BigInt('0x' + P7943.panes.substr(idx * 13, 13)).toString(2).padStart(49, '0'); }
function readPrint(){
  const counts = [], gridBit = [];              // row-major, west to east
  for (let k = 0; k < NX * NY; k++) { const c = [...paneBits(k)].filter(x => x === '1').length; counts.push(c); gridBit.push(c > 24 ? 1 : 0); }
  const phys = [], physCell = [];               // ox order: even rows east, odd rows west
  for (let j = 0; j < NY; j++) for (let t = 0; t < NX; t++) { const i = j % 2 ? NX - 1 - t : t; phys.push(gridBit[j*NX+i]); physCell.push(j*NX+i); }
  return {counts, gridBit, phys, physCell};
}
const placeOf = j => (37 * j + 119) % L3;
const lies = j => popc(j) & 1;
function decodeRegister(phys){
  const logical = []; for (let j = 0; j < L3; j++) logical.push(phys[placeOf(j)] ^ lies(j));
  const copies = [0,1,2].map(k => logical.slice(k*T, (k+1)*T));
  const maj = []; for (let t = 0; t < T; t++) maj.push(copies[0][t] + copies[1][t] + copies[2][t] >= 2 ? 1 : 0);
  return {logical, copies, maj, bytes: bitsToBytes(maj)};
}
function encodeRegister(bytes, corrupt, rnd = Math.random){
  const m = bytesToBits(bytes), copies = [m.slice(), m.slice(), m.slice()];
  if (corrupt) for (let t = 0; t < T; t++) copies[Math.floor(rnd() * 3)][t] ^= 1;
  const logical = copies.flat(), phys = new Array(L3);
  for (let j = 0; j < L3; j++) phys[placeOf(j)] = logical[j] ^ lies(j);
  return phys;
}
function bitsToBytes(b){ const o = new Uint8Array(b.length >> 3); for (let i = 0; i < b.length; i++) o[i >> 3] |= b[i] << (7 - (i & 7)); return o; }
function bytesToBits(B){ const o = []; for (const x of B) for (let k = 7; k >= 0; k--) o.push((x >> k) & 1); return o; }
const hex = B => Array.from(B, x => x.toString(16).padStart(2, '0')).join('');

// ---- entry B: rain ----
function rain(K){
  const ring = P7943.ring.match(/../g).map(h => parseInt(h, 16)), N = ring.length, wins = [];
  for (let s = 0; s < N; s += 9) {
    const w = 41 + (K + s) % 149, srt = [];
    for (let k = 0; k < w; k++) srt.push(ring[(s + k) % N]);
    srt.sort((a, b) => a - b);
    const med = srt[(w - 1) >> 1]; let d = 0; for (const x of srt) d += Math.abs(x - med);
    wins.push({start: s, w, med, dist: d, sorted: srt});
  }
  return {ring, wins, text: wins.map(x => x.med + ',' + x.dist).join(',')};
}

// ---- entry C: spindles ----
function cyclesOf(perm){
  const M = perm.length, seen = new Uint8Array(M), where = new Array(M), cycles = [];
  for (let s = 0; s < M; s++) { if (seen[s]) continue; const c = []; let x = s; while (!seen[x]) { seen[x] = 1; c.push(x); x = perm[x]; }
    c.forEach((x, k) => where[x] = [cycles.length, k]); cycles.push(c); }
  return {cycles, where};
}
function spindles(K){
  const perm = P7943.perm, M = perm.length, {cycles, where} = cyclesOf(perm);
  const strokes = BigInt(P7943.strokesLine) + BigInt(K), rows = [];
  for (let q = 1; q <= 64; q++) {
    const s = (K + q*q) % M, [ci, k] = where[s], c = cycles[ci], L = c.length, r = Number(strokes % BigInt(L));
    rows.push({q, start: s, L, r, ci, final: c[(k + r) % L]});
  }
  return {M, cycles, where, strokes, rows, text: rows.map(x => x.final).join(',')};
}
function runPacket(){
  const pr = readPrint(), dec = decodeRegister(pr.phys), A = sealBytes(dec.bytes);
  const KB = parseInt(A.slice(0, 8), 16), rb = rain(KB), B = sealText(rb.text);
  const KC = parseInt(B.slice(0, 8), 16), sp = spindles(KC), C = sealText(sp.text);
  return {pr, dec, A, KB, rb, B, KC, sp, C};
}
