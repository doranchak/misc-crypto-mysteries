// Plain-JS Enigma (models I, M3, M4 with plugboard; stepping as in the real machine and cryptii).
// Used by index.html and tested against the real cryptii code by work/test_page_js.mjs.
const ENIGMA = (() => {
  const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
  const ROT = {
    I: ['EKMFLGDQVZNTOWYHXUSPAIBRCJ', 'Q'], II: ['AJDKSIRUXBLHWTMCQGZNPYFVOE', 'E'],
    III: ['BDFHJLCPRTXVZNYEIWGAKMUSQO', 'V'], IV: ['ESOVPZJAYQUIRHXLNFTGKDCMWB', 'J'],
    V: ['VZBRGITYUPSDNHLXAWMJQOFECK', 'Z'], VI: ['JPGVOUMFYQBENHZRDKASXLICTW', 'ZM'],
    VII: ['NZJHGRCXMYSWBOUFAIVLPEKQDT', 'ZM'], VIII: ['FKQHTLXOCBJSPDZRAMEWNIUYGV', 'ZM'],
    Beta: ['LEYJVCNIXWPBQMDRTAKZGFUHOS', ''], Gamma: ['FSOKANUERHMBTIYCWLQPZXVGJD', '']
  }
  const REF = {
    A: 'EJMZALYXVBWFCRQUONTSPIKHGD', B: 'YRUHQSLDPXNGOKMIEBFZCWVJAT', C: 'FVPJIAOYEDRZXWGCTKUQSBNMHL',
    'B-thin': 'ENKQAUYWJICOPBLMDXZVFTHRGS', 'C-thin': 'RDOBJNTKVEHMLFCWZAXGYIPSUQ'
  }
  const idx = c => A.indexOf(c.toUpperCase())
  const mod = x => ((x % 26) + 26) % 26
  function through (c, wiring, off, inv) {
    c = mod(c + off)
    c = inv ? wiring.indexOf(A[c]) : idx(wiring[c])
    return mod(c - off)
  }
  // cfg: {rotors:['I','II','III'], reflector:'B', start:'AAA', rings:'AAA', plugs:'AB CD', fourth:null|'Beta', fourthStart:'A', fourthRing:'A'}
  function parsePlugs (s) {
    const pb = [...Array(26).keys()]
    const err = []
    for (const p of (s || '').toUpperCase().split(/[^A-Z]+/).filter(Boolean)) {
      if (p.length !== 2) { err.push(p); continue }
      const a = idx(p[0]); const b = idx(p[1])
      if (a === b || pb[a] !== a || pb[b] !== b) { err.push(p); continue }
      pb[a] = b; pb[b] = a
    }
    return { pb, err }
  }
  function run (text, cfg, keepFormat) {
    const pos = [...cfg.start.toUpperCase()].map(idx)
    const rg = [...cfg.rings.toUpperCase()].map(idx)
    const rot = cfg.rotors.map(r => ROT[r])
    const { pb } = parsePlugs(cfg.plugs)
    const refl = REF[cfg.reflector]
    const f4 = cfg.fourth ? ROT[cfg.fourth][0] : null
    const off4 = cfg.fourth ? mod(idx(cfg.fourthStart || 'A') - idx(cfg.fourthRing || 'A')) : 0
    let out = ''
    const trace = []
    for (const ch of text) {
      const c0 = idx(ch)
      if (c0 < 0) { if (keepFormat) out += ch; continue }
      // stepping (double-step of the middle rotor)
      if (rot[1][1].includes(A[pos[1]])) { pos[0] = mod(pos[0] + 1); pos[1] = mod(pos[1] + 1) } else if (rot[2][1].includes(A[pos[2]])) pos[1] = mod(pos[1] + 1)
      pos[2] = mod(pos[2] + 1)
      const path = [A[c0]]
      let c = pb[c0]; path.push(A[c])
      for (let j = 2; j >= 0; j--) { c = through(c, rot[j][0], pos[j] - rg[j], false); path.push(A[c]) }
      if (f4) { c = through(c, f4, off4, false); path.push(A[c]) }
      c = idx(refl[c]); path.push(A[c])
      if (f4) { c = through(c, f4, off4, true); path.push(A[c]) }
      for (let j = 0; j < 3; j++) { c = through(c, rot[j][0], pos[j] - rg[j], true); path.push(A[c]) }
      c = pb[c]; path.push(A[c])
      out += A[c]
      trace.push({ inp: A[c0], out: A[c], win: pos.map(p => A[p]).join(''), path })
    }
    return { out, trace }
  }
  function group5 (s) { return s.replace(/(.{5})/g, '$1 ').trim() }
  return { run, parsePlugs, group5, ROT, REF, A }
})()
if (typeof module !== 'undefined') module.exports = ENIGMA
