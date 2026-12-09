// Run the page's CORE section in node and check it against the Python decoder.
// usage: node work/check_js.mjs index.html
import fs from 'fs';
const html = fs.readFileSync(process.argv[2], 'utf8');
const data = html.match(/const DATA = (\{.*?\});\n/s)[1];
const core = html.slice(html.indexOf('// ---------- CORE'), html.indexOf('// ---------- END CORE'));
const f = new Function(`const DATA = ${data};\n${core}\nreturn {DATA, decodeAll, reachSheet, encode, methodOfHour, TW};`);
const {DATA, decodeAll, reachSheet, encode, methodOfHour} = f();
const a = decodeAll(false), b = decodeAll(true);
console.log('JS decoder:', a.ok, '/350; with slips:', b.ok, '/350; python:', DATA.py.matches);
let same = 0; for (let i = 0; i < 350; i++) if (a.msg[i] === DATA.py.decoded[i]) same++;
console.log('identical to python output at', same, '/350 positions');
// encoder round trip on every non-M6 tweet's real text and wanted string
let solved = 0, tried = 0, t0 = Date.now();
for (const t of DATA.tweets) {
  const m = methodOfHour(t.hour); if (m === 6) continue; tried++;
  const R = reachSheet(t.letters, t.base, t.k, m, t.hour >= 12);
  const {best} = encode(R, t.want, t.k);
  if (best) solved++;
}
console.log(`encoder finds a tail for ${solved}/${tried} real tweets in ${Date.now() - t0} ms`);
