// SIGABA CSP-889 / CSP-2900 simulator (JS port of Nils Kopal's Sigaba.java, MTC3 2021).
// Key string format (as in sigaba.jar): cipher rotors (5 x digit+N/R), control rotors (5 x digit+N/R),
// index rotors (5 digits 0-4), cipher positions (5 letters), control positions (5 letters), index positions (5 digits).
const SIGABA = (() => {
  const WIR = ["YCHLQSUGBDIXNZKERPVJTAWFOM", "INPXBWETGUYSAOCHVLDMQKZJFR", "WNDRIOZPTAXHFJYQBMSVEKUCGL",
    "TZGHOBKRVUXLQDMPNFWCJYEIAS", "YWTAHRQJVLCEXUNGBIPZMSDFOK", "QSLRBTEKOGAICFWYVMHJNXZUDP",
    "CHJDQIGNBSAKVTUOXFWLEPRMZY", "CDFAJXTIMNBEQHSUGRYLWZKVPO", "XHFESZDNRBCGKQIJLTVMUOYAPW",
    "EZJQXMOGYTCSFRIUPVNADLHWBK"];
  const IDXW = [[7, 5, 9, 1, 4, 8, 2, 6, 3, 0], [3, 8, 1, 0, 5, 9, 2, 7, 6, 4], [4, 0, 8, 6, 1, 5, 3, 2, 9, 7],
    [3, 9, 8, 0, 5, 2, 6, 1, 7, 4], [6, 4, 9, 7, 1, 3, 5, 2, 8, 0]];
  const IN889 = [9, 1, 2, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8];
  const IN2900 = [9, 1, 2, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6, -1, -1, -1, 7, 7, 0, 0, 8, 8, 8, 8];
  const OUT = [1, 5, 5, 4, 4, 3, 3, 2, 2, 1];
  const W = WIR.map(s => [...s].map(c => c.charCodeAt(0) - 65));
  const WI = W.map(w => { const r = new Array(26); w.forEach((v, i) => r[v] = i); return r; });
  const m26 = x => ((x % 26) + 26) % 26;
  const l2r = (r, rev, p, x) => !rev ? m26(W[r][(x + p) % 26] - p) : m26(p - WI[r][m26(p - x)]);
  const r2l = (r, rev, p, x) => !rev ? m26(WI[r][(x + p) % 26] - p) : m26(p - W[r][m26(p - x)]);
  const adv = (rev, revm, p) => (rev ^ revm) ? (p + 1) % 26 : (p + 25) % 26;

  function parseKey(k) {
    k = k.trim().toUpperCase();
    if (!/^([0-9][NR]){10}[0-4]{5}[A-Z]{10}[0-9]{5}$/.test(k)) throw new Error("key must look like 0R1N2N3N4R5N6N7R8N9N01234ABCDEFGHIJ01234");
    const K = { cr: [], crev: [], kr: [], krev: [], ir: [], cp: [], kp: [], ip: [] };
    for (let i = 0; i < 5; i++) {
      K.cr.push(+k[2 * i]); K.crev.push(k[2 * i + 1] === 'R');
      K.kr.push(+k[10 + 2 * i]); K.krev.push(k[11 + 2 * i] === 'R');
      K.ir.push(+k[20 + i]); K.cp.push(k.charCodeAt(25 + i) - 65); K.kp.push(k.charCodeAt(30 + i) - 65); K.ip.push(+k[35 + i]);
    }
    return K;
  }
  // returns {out, trace[]} ; trace holds the machine state before each letter
  function run(keyStr, text, decrypt, model) {
    model = model || 889;
    const K = parseKey(keyStr);
    const cp = K.cp.slice(), kp = K.kp.slice();
    const idx = c => { for (let r = 0; r < 5; r++) c = (IDXW[K.ir[r]][(c + K.ip[r]) % 10] - K.ip[r] + 10) % 10; return c; };
    const ctl = c => { const path = [c]; for (let r = 4; r >= 0; r--) { c = r2l(K.kr[r], K.krev[r], kp[r], c); path.push(c); } return path; };
    const letters = [...text.toUpperCase()].filter(c => c >= 'A' && c <= 'Z').map(c => c.charCodeAt(0) - 65);
    let out = ""; const trace = [];
    for (const x of letters) {
      const st = { cp: cp.slice(), kp: kp.slice(), in: x };
      let c = x; const cpath = [c];
      if (decrypt) for (let r = 4; r >= 0; r--) { c = r2l(K.cr[r], K.crev[r], cp[r], c); cpath.push(c); }
      else for (let r = 0; r <= 4; r++) { c = l2r(K.cr[r], K.crev[r], cp[r], c); cpath.push(c); }
      out += String.fromCharCode(65 + c);
      st.out = c; st.cpath = cpath;
      let mv = 0; const act = [];
      const lo = model === 889 ? 5 : 3, hi = 8;
      for (let i = lo; i <= hi; i++) {
        const p = ctl(i); const o = p[5];
        const ii = model === 889 ? IN889[o] : IN2900[o];
        if (ii === -1) { act.push({ in: i, ctlOut: o, idxIn: -1 }); continue; }
        const io = idx(ii); const mag = OUT[io] - 1; mv |= 1 << mag;
        act.push({ in: i, ctlOut: o, idxIn: ii, idxOut: io, magnet: mag, path: p });
      }
      st.mask = mv; st.active = act; trace.push(st);
      for (let i = 0; i < 5; i++) if (mv >> i & 1) cp[i] = adv(K.crev[i], model === 2900 && (i === 1 || i === 3), cp[i]);
      if (kp[2] === 14) { if (kp[3] === 14) kp[1] = adv(K.krev[1], false, kp[1]); kp[3] = adv(K.krev[3], false, kp[3]); }
      kp[2] = adv(K.krev[2], false, kp[2]);
    }
    return { out, trace, key: K };
  }
  return { run, parseKey };
})();
if (typeof module !== 'undefined') module.exports = SIGABA;
