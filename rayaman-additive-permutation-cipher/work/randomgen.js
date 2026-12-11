// JavaScript port of rayaman's Lua bin/numbers/random.lua (RandomLua v0.3.1 + randomGen:newND).
// JS numbers are IEEE doubles like Lua 5.1/LuaJIT numbers, so the float rounding in the
// Mersenne-twister seeding is reproduced exactly.
const RG = (() => {
  const lmod = (a, b) => a - Math.floor(a / b) * b;
  const normalize = n => lmod(n, 2147483648);
  function bitAnd(a, b) { let r = 0;
    for (let m = 0; m < 32; m++) { if (lmod(a, 2) === 1 && lmod(b, 2) === 1) r += 2 ** m;
      if (lmod(a, 2) !== 0) a -= 1; if (lmod(b, 2) !== 0) b -= 1; a /= 2; b /= 2; }
    return normalize(r); }
  function bitXor(a, b) { let r = 0;
    for (let m = 0; m < 32; m++) { if (lmod(a, 2) !== lmod(b, 2)) r += 2 ** m;
      if (lmod(a, 2) !== 0) a -= 1; if (lmod(b, 2) !== 0) b -= 1; a /= 2; b /= 2; }
    return normalize(r); }
  function Twister(s) { this.mt = new Array(624).fill(0); this.index = 0;
    const mt = this.mt; mt[0] = normalize(s);
    for (let i = 1; i < 624; i++) mt[i] = normalize(1812433253 * bitXor(mt[i - 1], Math.floor(mt[i - 1] / 1073741824)) + i); }
  Twister.prototype.random = function (a, b) { const mt = this.mt; let y;
    if (this.index === 0) for (let i = 0; i < 624; i++) { y = lmod(mt[(i + 1) % 624], 2147483648);
      mt[i] = bitXor(mt[(i + 397) % 624], Math.floor(y / 2)); if (lmod(y, 2) !== 0) mt[i] = bitXor(mt[i], 2567483615); }
    y = mt[this.index];
    y = bitXor(y, Math.floor(y / 2048));
    y = bitXor(y, bitAnd(normalize(y * 128), 2636928640));
    y = bitXor(y, bitAnd(normalize(y * 32768), 4022730752));
    y = bitXor(y, Math.floor(y / 262144));
    this.index = (this.index + 1) % 624;
    return a + lmod(y, b - a + 1); };
  function LCG(s) { this.x = normalize(s); }
  LCG.prototype.random = function (a, b) { const y = lmod(1103515245 * this.x + 12345, 65536); this.x = y; return a + lmod(y, b - a + 1); };
  function MWC(s) { this.c = 12345; this.x = normalize(s); }
  MWC.prototype.random = function (a, b) { const t = 1103515245 * this.x + this.c, y = lmod(t, 65536);
    this.x = y; this.c = Math.floor(t / 65536); return a + lmod(y, b - a + 1); };
  // randomGen:newND(1, n, seed):nextInt() until all n values are drawn.
  // Returns {key: additives in order, log: every draw [generator, value, rejected?]}
  function newND(n, seed) {
    const g = [new Twister(seed), new LCG(seed), new MWC(seed)], names = ['MT', 'LCG', 'MWC'];
    const seen = new Set(), key = [], log = []; let pos = 0;
    while (key.length < n) { const t = g[pos].random(1, n), gen = names[pos]; pos = (pos + 1) % 3;
      if (seen.has(t)) { log.push([gen, t, 1]); continue; }
      seen.add(t); key.push(t); log.push([gen, t, 0]); }
    return { key, log };
  }
  return { newND };
})();
if (typeof module !== 'undefined') module.exports = RG;
