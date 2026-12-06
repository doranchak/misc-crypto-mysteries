// Rev-7: independent rebuild of the 168 dropped hex digits; prints the alternatives in the four ambiguous spans.
// usage: node work/rev7_spans.js ./zcrypto.js data/public_transcriptions/rev7.txt
const ZC = require(require('path').resolve(process.argv[2])); const fs = require('fs');
const lay = ZC.rev7Layout(fs.readFileSync(process.argv[3], 'utf8')); const r = ZC.rev7Search(lay);
const bf = ZC.Blowfish('Zombies', true); const P = r.candidates.map(c => ZC.cfb8Decrypt(bf, c, ZC.asciiIV(8)));
for (const [a, b] of [[46, 58], [218, 231], [398, 411], [622, 630]]) {
  const v = new Map(); for (const p of P) { const s = JSON.stringify(ZC.str(p.slice(a, b))); v.set(s, (v.get(s) || 0) + 1); }
  console.log(a + '-' + b, [...v.entries()].map(([s, n]) => s + ' x' + n).join('   '));
}
console.log('frontier max', Math.max(...r.frontier));
