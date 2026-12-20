// Cross-check the report's plain-JS Enigma (enigma_page.js) against the real cryptii encoder on random settings.
// usage: node test_page_js.mjs CRYPTII_REPO
import path from 'path'
import { createRequire } from 'module'
const require = createRequire(import.meta.url)
const fs = require('fs')
const src = fs.readFileSync(new URL('./enigma_page.js', import.meta.url), 'utf8')
const ENIGMA = new Function(src + '; return ENIGMA')()
const repo = path.resolve(process.argv[2])
const { default: EnigmaEncoder } = await import(path.join(repo, 'src/Encoder/Enigma.js'))
const { default: Chain } = await import(path.join(repo, 'src/Chain.js'))
const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
const R = n => Math.floor(Math.random() * n)
let ok = 0; let bad = 0
for (let t = 0; t < 300; t++) {
  const m4 = t % 3 === 2
  const names = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
  const rot = [names[R(8)], names[R(8)], names[R(8)]]
  const pos = [R(26), R(26), R(26)]; const rg = [R(26), R(26), R(26)]
  const L = [...A].sort(() => Math.random() - 0.5).join('')
  const np = R(11); const plugs = []
  for (let i = 0; i < np; i++) plugs.push(L[2 * i] + L[2 * i + 1])
  const text = Array.from({ length: 80 }, () => A[R(26)]).join('')
  const s = { plugboard: plugs.join(' ').toLowerCase() }
  let cfg
  if (m4) {
    const f = R(2) ? 'beta' : 'gamma'; const fp = R(26); const fr = R(26)
    Object.assign(s, { model: 'M4', reflector: R(2) ? 'UKW-B-thin' : 'UKW-C-thin', rotor1: f, position1: fp + 1, ring1: fr + 1 })
    rot.forEach((r, i) => { s[`rotor${i + 2}`] = r; s[`position${i + 2}`] = pos[i] + 1; s[`ring${i + 2}`] = rg[i] + 1 })
    cfg = { rotors: rot, reflector: s.reflector.replace('UKW-', ''), start: pos.map(p => A[p]).join(''), rings: rg.map(p => A[p]).join(''), plugs: plugs.join(' '), fourth: f === 'beta' ? 'Beta' : 'Gamma', fourthStart: A[fp], fourthRing: A[fr] }
  } else {
    const refl = ['UKW-B', 'UKW-C'][R(2)]
    Object.assign(s, { model: 'M3', reflector: refl })
    rot.forEach((r, i) => { s[`rotor${i + 1}`] = r; s[`position${i + 1}`] = pos[i] + 1; s[`ring${i + 1}`] = rg[i] + 1 })
    cfg = { rotors: rot, reflector: refl.replace('UKW-', ''), start: pos.map(p => A[p]).join(''), rings: rg.map(p => A[p]).join(''), plugs: plugs.join(' ') }
  }
  const e = new EnigmaEncoder(); e.setSettingValues(s)
  const ref = (await Promise.resolve(e.encode(Chain.wrap(text.toLowerCase())))).getString().replace(/ /g, '').toUpperCase()
  const mine = ENIGMA.run(text, cfg).out
  if (ref === mine) ok++; else { bad++; if (bad < 4) console.log('MISMATCH', JSON.stringify(s), ref.slice(0, 20), mine.slice(0, 20)) }
}
console.log('page JS vs cryptii: ok', ok, 'mismatch', bad)
