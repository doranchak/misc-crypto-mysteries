// Core of the 12-year-old's cipher (r/codes 1gbani7) - shared by the report page and the node self-test.
const A = 'abcdefghijklmnopqrstuvwxyz';
function lettersOnly(s) { return s.toLowerCase().replace(/[^a-z]/g, ''); }
function collapse(s) { let o = ''; for (const ch of s) { if (o.length && o[o.length - 1] === ch) continue; o += ch; } return o; }
function doubleLetters(s, set) { let o = ''; for (const ch of s) o += set.includes(ch) ? ch + ch : ch; return o; }
function undouble(s, set) {
  let o = '';
  for (let i = 0; i < s.length;) { o += s[i]; i += (set.includes(s[i]) && s[i + 1] === s[i]) ? 2 : 1; }
  return o;
}
function caesar(s, k) { return s.replace(/[a-z]/g, ch => A[((ch.charCodeAt(0) - 97 + k) % 26 + 26) % 26]); }
// stage maps: each returns R x C array of stream indices (0-based)
function mapFilled(R, C) {            // grid after filling: columns right->left, each bottom->top
  const G = [];
  for (let r = 0; r < R; r++) { const row = []; for (let c = 0; c < C; c++) row.push((C - 1 - c) * R + (R - 1 - r)); G.push(row); }
  return G;
}
function mapSnaked(R, C) {            // rows copied boustrophedon (row 1 L->R, row 2 R->L, ...)
  const G = mapFilled(R, C);
  return G.map((row, r) => r % 2 === 0 ? row.slice() : row.slice().reverse());
}
function zipCells(R, C) {             // list of swapped cell pairs [[g,j],[R-1-g,j]]
  const out = [];
  for (let g = 0; g < Math.floor(R / 2); g++) for (let j = 0; j < C; j += 2) out.push([[g, j], [R - 1 - g, j]]);
  return out;
}
function mapFinal(R, C) {             // after the zip = the posted ciphertext
  const F = mapSnaked(R, C);
  for (const [[a, j], [b]] of zipCells(R, C)) { const t = F[a][j]; F[a][j] = F[b][j]; F[b][j] = t; }
  return F;
}
function zipRows(rows) {
  const R = rows.length, out = rows.map(r => r.split(''));
  for (let g = 0; g < Math.floor(R / 2); g++) { const a = out[g], b = out[R - 1 - g]; for (let j = 0; j < Math.min(a.length, b.length); j += 2) { const t = a[j]; a[j] = b[j]; b[j] = t; } }
  return out.map(r => r.join(''));
}
function encryptStream(stream, k, R, C) {
  const s = caesar(stream, k), M = mapFinal(R, C);
  return M.map(row => row.map(i => s[i]).join(''));
}
function decryptRows(rows, k) {
  const R = rows.length, C = rows[0].length, M = mapFinal(R, C), out = new Array(R * C);
  for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) out[M[r][c]] = rows[r][c];
  return caesar(out.join(''), -k);
}
const COUNTRIES = ('nauru elsalvador vanuatu chad peru iran iraq cuba fiji mali oman togo laos niger nepal chile china egypt ghana haiti india italy japan kenya libya malta qatar spain sudan syria tonga yemen benin gabon samoa palau tuvalu brazil canada france greece guinea israel jordan kuwait latvia malawi mexico monaco norway panama poland russia rwanda serbia sweden taiwan turkey uganda zambia').split(' ');
function padWords(gap, words) {     // fewest words (<=4) whose lengths sum exactly to gap; else cycle + cut
  if (gap <= 0) return '';
  const uniq = [...new Set(words.filter(w => w))];
  let frontier = [[]];
  for (let depth = 1; depth <= 4; depth++) {
    const next = [];
    for (const seq of frontier) for (const w of uniq) {
      const s = seq.concat([w]), L = s.join('').length;
      if (L === gap) return s.join('');
      if (L < gap && next.length < 20000) next.push(s);
    }
    frontier = next;
  }
  let p = ''; while (p.length < gap) for (const w of uniq) p += w;
  return p.slice(0, gap);
}
function autoGrid(n, words) {        // smallest R x C with C-R in {1,2}, R*C >= n, preferring exact country padding
  const cands = [];
  for (let R = 1; R <= 200; R++) for (const d of [1, 2]) { const C = R + d; if (R * C >= n) cands.push([R * C, R, C]); }
  cands.sort((a, b) => a[0] - b[0]);
  for (const [N, R, C] of cands.slice(0, 12)) {
    if (N === n || words.some(w => w) && exactPad(N - n, words)) return [R, C];
  }
  return [cands[0][1], cands[0][2]];
}
function exactPad(gap, words) {
  const uniq = [...new Set(words.filter(w => w))]; const ok = new Array(gap + 1).fill(false); ok[0] = true;
  for (let i = 1; i <= gap; i++) for (const w of uniq) if (w.length <= i && ok[i - w.length]) { ok[i] = true; break; }
  return ok[gap];
}
function prepare(text, dbl) { return doubleLetters(collapse(lettersOnly(text)), dbl); }
function encrypt(text, k, R, C, dbl, words) {
  const stream = prepare(text, dbl);
  if (!R || !C) [R, C] = autoGrid(stream.length, words);
  if (R * C < stream.length) throw new Error('grid too small: ' + R + 'x' + C + ' < ' + stream.length);
  const pad = padWords(R * C - stream.length, words);
  return { stream, pad, R, C, rows: encryptStream(stream + pad, k, R, C) };
}
const EN = [8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074];
function chiShifts(s) {
  const cnt = new Array(26).fill(0); for (const ch of s) cnt[ch.charCodeAt(0) - 97]++;
  const n = s.length, out = [];
  for (let k = 0; k < 26; k++) { let chi = 0; for (let i = 0; i < 26; i++) { const e = EN[i] / 100 * n, o = cnt[(i + k) % 26]; chi += (o - e) * (o - e) / e; } out.push([chi, k]); }
  return out.sort((a, b) => a[0] - b[0]);
}
function stripPadding(s, words) {    // longest suffix made only of the given words
  const uniq = [...new Set(words.filter(w => w))]; let best = 0;
  const ok = new Array(s.length + 1).fill(false); ok[s.length] = true;
  for (let i = s.length - 1; i >= 0; i--) for (const w of uniq) if (s.startsWith(w, i) && ok[i + w.length]) { ok[i] = true; break; }
  for (let i = 0; i <= s.length; i++) if (ok[i]) { best = s.length - i; break; }
  return best >= 4 ? best : 0;
}
if (typeof module !== 'undefined') module.exports = { lettersOnly, collapse, doubleLetters, undouble, caesar, mapFilled, mapSnaked, mapFinal, zipCells, zipRows, encryptStream, decryptRows, padWords, autoGrid, exactPad, prepare, encrypt, chiShifts, stripPadding, COUNTRIES };
