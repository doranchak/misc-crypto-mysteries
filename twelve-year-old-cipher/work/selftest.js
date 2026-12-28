// node self-test: prints booleans/numbers only
const X = require('./core.js'); const fs = require('fs');
const T = JSON.parse(fs.readFileSync(__dirname + '/../results/transcription.json'));
const P = JSON.parse(fs.readFileSync(__dirname + '/../private/model_decrypt_check.json'));
const K = { 1: 9, 2: 12, 3: 12 }, PAD = { 1: 'nauru', 2: 'elsalvadorvanuatu', 3: 'elsalvadorvanuatu' };
for (const key of ['1', '2', '3']) {
  const rows = T[key], R = rows.length, C = rows[0].length, k = K[key];
  const raw = X.decryptRows(rows, k), clean = X.undouble(raw, 'hiuy');
  const plain = P[key].text.slice(0, -PAD[key].length);
  const e = X.encrypt(plain, k, 0, 0, 'hiuy', X.COUNTRIES);
  const strip = X.stripPadding(clean, X.COUNTRIES);
  console.log(key, 'chiTop', X.chiShifts(rows.join(''))[0][1], 'decOK', clean === P[key].text,
    'autoGrid', e.R + 'x' + e.C, 'gridOK', e.R === R && e.C === C, 'padOK', e.pad === PAD[key], 'encOK', JSON.stringify(e.rows) === JSON.stringify(rows), 'strip', strip);
}
// demo round trip
const demo = "I followed the rules.";
const d = X.encrypt(demo, 12, 0, 0, 'hiuy', X.COUNTRIES);
console.log('demo', d.R, d.C, d.pad, X.undouble(X.decryptRows(d.rows, 12), 'hiuy') === X.collapse(X.lettersOnly(demo)) + d.pad);
