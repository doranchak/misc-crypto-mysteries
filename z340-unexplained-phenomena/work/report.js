/* Z340 unexplained phenomena: visualizer, cycle explorer, encoder/decoder.  Data in window.D (built by build_report.py). */
(function () {
'use strict';
const D = window.D;
const C = D.C, P = D.P, PTO = D.PTO, KEY = D.KEY, HOMS = D.HOMS;
const PTI = new Array(340); PTO.forEach((p, j) => { PTI[p] = j; });
const $ = id => document.getElementById(id);
function el(tag, cls, txt) { const e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; return e; }

/* ---------------- reading orders ---------------- */
function rowsOrder(rows, rev) { const o = []; rows.forEach(r => { for (let c = 0; c < 17; c++) o.push(r * 17 + (rev ? 16 - c : c)); }); return o; }
function range(a, b) { const o = []; for (let i = a; i < b; i++) o.push(i); return o; }
function antidiag(rows) { const o = []; const r0 = rows[0]; for (let d = 0; d < rows.length + 16; d++) rows.forEach(r => { const c = d - (r - r0); if (c >= 0 && c < 17) o.push(r * 17 + c); }); return o; }
const ORDERS = {
  'cipher rows (normal reading)': rowsOrder(range(0, 20)),
  'cipher rows, reversed': rowsOrder(range(0, 20)).reverse(),
  'plaintext order (knight\'s-move path)': PTO.slice(),
  'plaintext order, reversed': PTO.slice().reverse(),
  'cipher columns': (() => { const o = []; for (let c = 0; c < 17; c++) for (let r = 0; r < 20; r++) o.push(r * 17 + c); return o; })(),
  'rows 10–20, then 1–9': rowsOrder(range(9, 20).concat(range(0, 9))),
  'rows 10–18, then 1–9, then 19–20': rowsOrder(range(9, 18).concat(range(0, 9), [18, 19])),
  'top/bottom interleaved (1,20,2,19,…)': rowsOrder([0, 19, 1, 18, 2, 17, 3, 16, 4, 15, 5, 14, 6, 13, 7, 12, 8, 11, 9, 10]),
  'anti-diagonals, by section': antidiag(range(0, 9)).concat(antidiag(range(9, 18)), antidiag([18, 19])),
  'triangle-method grid rows (row r from col 2r)': (() => { const o = []; for (let r = 0; r < 18; r++) for (let c = 0; c < 17; c++) o.push(r * 17 + (c + 2 * (r % 9)) % 17); return o.concat(rowsOrder([18, 19])); })(),
};
function lruRate(sym, let_, homs, order, onlyLetter) {
  const last = {}; let hit = 0, n = 0;
  order.forEach((p, t) => {
    const l = let_[p]; if (onlyLetter && l !== onlyLetter) return;
    const m = homs[l] ? homs[l].length : 1; if (m < 2) return;
    const d = last[l] || (last[l] = {}); const x = sym[p];
    const ks = Object.keys(d);
    if (ks.length === m) { let best = null; ks.forEach(k => { if (best === null || d[k] < d[best]) best = k; }); n++; if (best === x) hit++; }
    d[x] = t;
  });
  return { hit, n, rate: n ? hit / n : NaN };
}

/* ---------------- visualizer ---------------- */
const grid = $('vgrid');
let sel = null, overlay = 'none', view = 'cipher', showLetters = true, orderName = Object.keys(ORDERS)[0], step = 340, band = [7, 14];
const cells = [];
function cellAt(r, c) { return view === 'cipher' ? r * 17 + c : PTO[r * 17 + c]; }
function buildGrid() {
  grid.innerHTML = '';
  for (let r = 0; r < 20; r++) {
    const lab = el('div', 'rl', String(r + 1)); grid.appendChild(lab);
    if (r === 9 || r === 18) lab.classList.add('secstart');
    for (let c = 0; c < 17; c++) {
      const d = el('div', 'vc'); const g = el('span', 'zg'); const l = el('span', 'lt');
      d.appendChild(g); d.appendChild(l); grid.appendChild(d);
      d.dataset.r = r; d.dataset.c = c;
      if (r === 9 || r === 18) d.classList.add('secstart');
      d.addEventListener('click', () => { const p = cellAt(r, c); sel = (sel === C[p]) ? null : C[p]; render(); });
      cells.push(d);
    }
  }
}
function render() {
  const ord = ORDERS[orderName]; const rank = new Array(340); ord.forEach((p, i) => { rank[p] = i; });
  const viol = new Set(); D.viol.forEach(([a, b]) => { viol.add(a); viol.add(b); });
  const piv = new Set(D.pivotCells), pivC = new Set(D.pivotCorners), box = new Set(D.boxCells);
  const bandRows = new Set(); for (let r = band[0]; r <= band[1]; r++) bandRows.add(r - 1);
  const absent = new Set();
  if (overlay === 'band') {
    const inb = new Set(); for (let p = 0; p < 340; p++) if (bandRows.has(Math.floor((view === 'cipher' ? p : PTI[p]) / 17))) inb.add(C[p]);
    const cnt = {}; C.split('').forEach(s => { cnt[s] = (cnt[s] || 0) + 1; });
    Object.keys(cnt).forEach(s => { if (cnt[s] >= 2 && !inb.has(s)) absent.add(s); });
    $('bandinfo').textContent = absent.size + ' symbols (used at least twice) never occur in rows ' + band[0] + '–' + band[1] + ' of this view: ' + [...absent].join(' ') + '   (random homophones given the plaintext: about ' + (view === 'cipher' ? '10.3' : '8.8') + ' for rows 7–14)';
  } else $('bandinfo').textContent = '';
  cells.forEach(d => {
    const r = +d.dataset.r, c = +d.dataset.c, p = cellAt(r, c);
    d.firstChild.textContent = C[p]; d.lastChild.textContent = showLetters ? P[p] : '';
    d.className = 'vc' + ((r === 9 || r === 18) ? ' secstart' : '');
    if (sel) { if (C[p] === sel) d.classList.add('hl'); else if (P[p] === KEY[sel]) d.classList.add('hl2'); }
    if (overlay === 'viol' && viol.has(p)) d.classList.add('ov-viol');
    if (overlay === 'piv' && (piv.has(p) || box.has(p))) d.classList.add(pivC.has(p) ? 'ov-pivc' : (box.has(p) ? 'ov-box' : 'ov-piv'));
    if (overlay === 'band' && absent.has(C[p])) d.classList.add('ov-band');
    if (overlay === 'band' && bandRows.has(r)) d.classList.add('inband');
    if (step < 340) { if (rank[p] >= step) d.classList.add('faded'); if (rank[p] === step - 1) d.classList.add('cur'); }
  });
  // info panel
  const info = $('vinfo');
  if (sel) {
    const L = KEY[sel], occ = []; for (let p = 0; p < 340; p++) if (C[p] === sel) occ.push(p);
    info.innerHTML = '';
    const h = el('div'); h.appendChild(el('span', 'zg big', sel)); h.appendChild(document.createTextNode(' = plaintext ' + L + ', used ' + occ.length + '× in rows ' + [...new Set(occ.map(p => Math.floor(p / 17) + 1))].join(', ')));
    info.appendChild(h);
    const hs = el('div', 'small'); hs.appendChild(document.createTextNode('All symbols for ' + L + ': '));
    HOMS[L].forEach(s => { const sp = el('span', 'zg', s); sp.title = s; hs.appendChild(sp); hs.appendChild(document.createTextNode('×' + (C.split(s).length - 1) + '  ')); });
    info.appendChild(hs);
  } else info.textContent = 'Click a symbol to highlight every occurrence (dark) and the other symbols for the same letter (light).';
  renderCycles();
}
function renderCycles() {
  const ord = ORDERS[orderName]; const L = $('vletter').value;
  const all = lruRate(C, P, HOMS, ord); const one = lruRate(C, P, HOMS, ord, L);
  $('vlru').textContent = 'Least-recently-used rate in this order: all letters ' + (100 * all.rate).toFixed(1) + '% (' + all.hit + '/' + all.n + '); letter ' + L + ': ' + (isNaN(one.rate) ? '–' : (100 * one.rate).toFixed(0) + '% (' + one.hit + '/' + one.n + ')') + '.  Random choice ≈ 27%; Z408 = 73% (parts 1–2: 85–94%).';
  const seq = $('vseq'); seq.innerHTML = '';
  ord.forEach(p => { if (P[p] === L) { const s = el('span', 'zg', C[p]); s.title = 'row ' + (Math.floor(p / 17) + 1) + ', col ' + (p % 17 + 1); seq.appendChild(s); } });
}
function initViz() {
  if (!grid) return;
  buildGrid();
  const os = $('vorder'); Object.keys(ORDERS).forEach(k => os.appendChild(new Option(k, k)));
  const ls = $('vletter'); Object.keys(HOMS).sort().forEach(l => { if (HOMS[l].length > 1) ls.appendChild(new Option(l + ' (' + HOMS[l].length + ' symbols)', l)); }); ls.value = 'E';
  $('vview').onchange = e => { view = e.target.value; render(); };
  $('vlet').onchange = e => { showLetters = e.target.checked; render(); };
  $('vover').onchange = e => { overlay = e.target.value; $('bandctl').style.display = overlay === 'band' ? '' : 'none'; render(); };
  $('b0').onchange = $('b1').onchange = () => { band = [Math.min(+$('b0').value, +$('b1').value), Math.max(+$('b0').value, +$('b1').value)]; render(); };
  os.onchange = e => { orderName = e.target.value; render(); };
  ls.onchange = renderCycles;
  $('vstep').oninput = e => { step = +e.target.value; $('vstepv').textContent = step === 340 ? 'all' : step; render(); };
  $('vclear').onclick = () => { sel = null; render(); };
  render();
}

/* ---------------- encoder / decoder ---------------- */
function knightCells(n, base) { const o = []; for (let k = 0; k < n; k++) o.push((base + k % 9) * 17 + (2 * k) % 17); return o; }
function transposeLayout(len) {
  // returns cell index for each plaintext position: full 9x17 blocks use the knight's move, the rest goes row by row
  const pos = []; let blocks = Math.floor(len / 153), rem = len - 153 * blocks;
  for (let b = 0; b < blocks; b++) knightCells(153, 9 * b).forEach(x => pos.push(x));
  for (let i = 0; i < rem; i++) pos.push(153 * blocks + i);
  return pos;
}
function encipher(text, policy, transpose, rng) {
  let t = text.toUpperCase().replace(/K/g, 'V');
  const dropped = new Set((t.match(/[JQXZ]/g) || []));
  t = t.replace(/[^A-Z]/g, '').replace(/[JQXZ]/g, '');
  const n = t.length; const pos = transpose ? transposeLayout(n) : range(0, n);
  const ncell = Math.max(...pos) + 1; const letters = new Array(ncell).fill(null);
  pos.forEach((cell, j) => { letters[cell] = t[j]; });
  const sym = new Array(ncell).fill(null);
  const writeOrder = policy === 'cycle-pt' ? pos.slice() : range(0, ncell).filter(i => letters[i] !== null);
  const ptr = {}, last = {}; let tt = 0;
  writeOrder.forEach(cell => {
    const L = letters[cell]; const hs = HOMS[L]; let x;
    if (hs.length === 1) x = hs[0];
    else if (policy === 'random') x = hs[Math.floor(rng() * hs.length)];
    else if (policy === 'cycle-pt' || policy === 'cycle-row') { ptr[L] = (ptr[L] === undefined ? Math.floor(rng() * hs.length) : ptr[L] + 1); x = hs[ptr[L] % hs.length]; }
    else { // Zodiac's Z340 row rule
      const r = Math.floor(cell / 17); const used = new Set();
      for (let q = r * 17; q < r * 17 + 17; q++) if (sym[q] && letters[q] === L) used.add(sym[q]);
      const usedAbove = new Set(); if (r > 0) for (let q = (r - 1) * 17; q < r * 17; q++) if (sym[q] && letters[q] === L) usedAbove.add(sym[q]);
      let ok = hs.filter(h => !used.has(h) && !usedAbove.has(h)); if (!ok.length) ok = hs.filter(h => !used.has(h)); if (!ok.length) ok = hs;
      x = ok[Math.floor(rng() * ok.length)];
    }
    sym[cell] = x; last[x] = tt++;
  });
  return { sym, letters, pos, dropped: [...dropped], n };
}
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function findPivots(sym, rows) {
  let n = 0; const at = (r, c) => (r >= 0 && r < rows && c >= 0 && c < 17) ? sym[r * 17 + c] : undefined;
  const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  for (let r = 0; r < rows; r++) for (let c = 0; c < 17; c++) for (let i = 0; i < 4; i++) for (let j = i + 1; j < 4; j++) {
    const a = dirs[i], b = dirs[j]; if (a[0] * b[0] + a[1] * b[1] !== 0) continue;
    let ok = true; for (let k = 3; k >= 1 && ok; k--) { const x = at(r - a[0] * k, c - a[1] * k), y = at(r - b[0] * k, c - b[1] * k); if (x === undefined || x === null || x !== y) ok = false; }
    if (ok) n++;
  }
  return n;
}
function runEncoder() {
  const seed = +$('eseed').value || 1; const rng = mulberry(seed);
  const res = encipher($('etext').value, $('epolicy').value, $('etrans').checked, rng);
  const out = $('eout'); out.innerHTML = '';
  const rows = Math.ceil(res.sym.length / 17);
  for (let r = 0; r < rows; r++) { const line = el('div', 'zline'); for (let c = 0; c < 17; c++) { const s = res.sym[r * 17 + c]; line.appendChild(el('span', 'zg', s || ' ')); } out.appendChild(line); }
  const ascii = []; for (let r = 0; r < rows; r++) ascii.push(res.sym.slice(r * 17, r * 17 + 17).map(s => s || ' ').join(''));
  $('eascii').value = ascii.join('\n');
  // stats
  const syms = res.sym.map(s => s || ''); const lets = res.letters.map(l => l || '');
  let norep = 0, dup = 0; for (let r = 0; r < rows; r++) { const row = syms.slice(r * 17, r * 17 + 17).filter(Boolean); const u = new Set(row).size; if (u === row.length && row.length === 17) norep++; dup += row.length - u; }
  const ordRow = range(0, syms.length).filter(i => syms[i]);
  const lr = lruRate(syms, lets, HOMS, ordRow), lp = lruRate(syms, lets, HOMS, res.pos);
  $('estats').textContent = res.n + ' letters; rows without a repeated symbol: ' + norep + '; duplicate symbols within rows: ' + dup + '; least-recently-used rate in row order ' + (100 * lr.rate).toFixed(0) + '%, in plaintext order ' + (100 * lp.rate).toFixed(0) + '%; pivots: ' + findPivots(syms, rows) + (res.dropped.length ? ';  dropped letters not in Zodiac\'s key: ' + res.dropped.join(' ') : '') + '. (Z340 itself: 9 rows, 18 duplicates, 40%, 29%, 2 pivots.)';
}
function untransposeZ340(symsOrLetters) { return PTO.map(p => symsOrLetters[p]).join(''); }
function runDecoder() {
  const raw = $('dtext').value.replace(/\s+/g, '');
  const unk = new Set(); const dec = raw.split('').map(s => { if (KEY[s]) return KEY[s]; unk.add(s); return '?'; }).join('');
  const lines = []; for (let i = 0; i < dec.length; i += 17) lines.push(dec.slice(i, i + 17));
  $('dplain').textContent = 'Letters in cipher order:\n' + lines.join('\n');
  let un = '';
  if (dec.length === 340) { un = untransposeZ340(dec.split('')); un = 'Untransposed (Zodiac\'s Z340 scheme):\n' + un.match(/.{1,17}/g).join('\n'); }
  else { const pos = transposeLayout(dec.length); un = 'Untransposed (generic knight\'s move):\n' + pos.map(p => dec[p] || '?').join('').match(/.{1,17}/g).join('\n'); }
  $('duntr').textContent = un + (unk.size ? '\nUnknown symbols: ' + [...unk].join(' ') : '');
}
function initCoder() {
  if (!$('etext')) return;
  $('ego').onclick = runEncoder; $('dgo').onclick = runDecoder;
  $('dtext').value = C.match(/.{17}/g).join('\n');
  runEncoder(); runDecoder();
}
/* key tables */
function initKey() {
  const t = $('keytable'); if (!t) return;
  const cnt = {}; C.split('').forEach(s => { cnt[s] = (cnt[s] || 0) + 1; });
  Object.keys(HOMS).sort().forEach(L => {
    const tr = el('tr'); tr.appendChild(el('td', 'num', L)); const td = el('td');
    HOMS[L].forEach(s => { const sp = el('span', 'kchip'); sp.appendChild(el('span', 'zg', s)); sp.appendChild(el('code', '', s)); sp.appendChild(el('span', 'small', '×' + cnt[s])); td.appendChild(sp); });
    tr.appendChild(td); tr.appendChild(el('td', 'num', String(P.split(L).length - 1))); t.appendChild(tr);
  });
  const t2 = $('symtable');
  Object.keys(KEY).sort((a, b) => cnt[b] - cnt[a] || (a < b ? -1 : 1)).forEach(s => {
    const tr = el('tr'); const td = el('td'); td.appendChild(el('span', 'zg', s)); tr.appendChild(td);
    tr.appendChild(el('td', '', s)); tr.appendChild(el('td', 'num', KEY[s])); tr.appendChild(el('td', 'num', String(cnt[s]))); t2.appendChild(tr);
  });
}
function selftest() {
  const errs = [];
  if (C.length !== 340) errs.push('C length');
  if (PTO.map(p => P[p]).join('').slice(0, 17) !== 'IHOPEYOUAREHAVING') errs.push('untransposition');
  const lr = lruRate(C, P, HOMS, ORDERS['cipher rows (normal reading)']);
  if (Math.abs(lr.rate - 0.4) > 1e-9) errs.push('lru ' + lr.rate);
  if (findPivots(C.split(''), 20) !== 2) errs.push('pivots');
  const st = $('selftest'); if (st) st.textContent = errs.length ? 'SELFTEST FAIL: ' + errs.join(', ') : 'selftest ok';
}
document.addEventListener('DOMContentLoaded', () => { initViz(); initCoder(); initKey(); selftest(); });
})();
