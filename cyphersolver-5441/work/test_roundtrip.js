// Round-trip and decode tests for work/cipher1635.js. Run: node work/test_roundtrip.js
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
require(path.join(__dirname, 'cipher1635.js'));
const C = globalThis.Cipher1635;
const tsv = f => fs.readFileSync(f, 'utf8').trim().split('\n').slice(1).map(l => l.split('\t'));
const K = path.join(ROOT, 'src/craigvg/repo/key1635');
C.init(tsv(path.join(K, 'alphabet_syllables.tsv')), tsv(path.join(K, 'nomenclator.tsv')));

const results = [];
function check(name, ok, info) { results.push({ name, ok, info }); console.log((ok ? 'PASS ' : 'FAIL ') + name + (info ? '  ' + info : '')); }

// 1. decode the D.157 transcription and compare with the published reading (holes as wildcards)
const tr = fs.readFileSync(path.join(ROOT, 'src/craigvg/repo/5441/transcription.txt'), 'utf8')
  .split('\n').filter(l => l && !l.startsWith('#')).map(l => l.split('\t')[1].replace(/CLEAR\{.*?\}/g, ' ')).join(' ');
const dec = C.decode(tr);
const reading = 'Para pasar moneda a Genova son necesarias dos galeras, y assi os ordeno que en reciviendo esta embieis dos de las de Genova bien # de infanteria, pues no podran hazeros falta, respeto de que el Marques de Villafranca llegara con brevedad con las diez galeras de su cargo; y advierto os que esto se ha de executar con todo secreto, ordenando al cabo # dos galeras que no toquen en puerto ninguno de Francia';
const re = new RegExp('^' + reading.split('#').map(C.loose).join('.+') + '$');
check('D.157 decode = reading (2 holes wild)', re.test(C.loose(dec.replace(/\[OvalSlash\]|\[he\]/g, 'qq'))), dec.length + ' letters');

// 2. round trip: encode the reading with random homophones 20 times, decode, compare
let rtOK = true;
for (let k = 0; k < 20; k++) {
  const enc = C.encode(reading.replace('#', 'reforzadas').replace('#', 'destas'), true);
  const toks = enc.map(g => g.t.join(' ')).join(' ');
  if (toks.indexOf('[') >= 0) { rtOK = false; break; }
  const back = C.decode(toks);
  if (C.loose(back) !== C.loose(reading.replace('#', 'reforzadas').replace('#', 'destas'))) { rtOK = false; console.log(back); break; }
}
check('encode -> decode round trip x20 (random homophones)', rtOK);

// 3. round trip with word breaks kept
const enc2 = C.encode('Su Magestad manda que el Marques de Santa Cruz embie las galeras a Genova con todo secreto', false);
const s2 = enc2.map(g => g.t.join(' ')).join(' | ');
const b2 = C.decode(s2);
check('round trip with word breaks', C.loose(b2) === C.loose('Su Magestad manda que el Marques de Santa Cruz embie las galeras a Genova con todo secreto'), s2 + '  =>  ' + b2);

// 4. the encoder rebuilds some of the clerk's own groupings
const ex = { 'galeras': '186 d', 'ordeno': '243 m', 'necesarias': '231< h', 'infante': 'Qunder^' };
for (const [w, want] of Object.entries(ex)) {
  const got = C.encode(w, false)[0].t.join(' ');
  check(`encode "${w}"`, C.decode(got).length > 0 && C.loose(C.decode(got)) === C.loose(w), got + ' (clerk: ' + want + ')');
}
fs.writeFileSync(path.join(ROOT, 'results/roundtrip_test.json'), JSON.stringify(results, null, 1));
process.exit(results.every(r => r.ok) ? 0 : 1);
