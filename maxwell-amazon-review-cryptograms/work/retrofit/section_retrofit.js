
// ================= section 1: retrofit test =================
const RT = DATA.retro;
const AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const LW = RT.PW.map((p) => Math.log2(p)), LL = RT.PL.map((p) => Math.log2(p)), LU = Math.log2(1 / 26);
const RARE = new Set('EJKNQUVXYZ');
const pct = (v, d = 1) => (v * 100).toFixed(d) + '%';
const nice = (s) => String(s).replace(/Vigenere/g, 'Vigenère');
const FAM_GROUP = {
  'natural initials': 's1', 'Title Case by strangers': 's1',
  'English letters / transposition': 's2',
  'Caesar / affine': 's3', 'simple substitution': 's3', 'Vigenere': 's3', 'Playfair': 's3', 'random letters': 's3',
};
const FAM_LABEL = {
  'natural initials': 'natural word initials (ordinary Amazon reviews)', 'Title Case by strangers': 'Title-Case capitals by strangers',
  'English letters / transposition': 'English letters (transposition / plain acrostic)', 'Caesar / affine': 'Caesar / affine',
  'simple substitution': 'simple substitution', 'Vigenere': 'Vigenère (key length 4-12)', 'Playfair': 'Playfair', 'random letters': 'random letters',
  'mimic (word-initial odds, random order)': 'mimic: word-initial letter counts, random order',
};
function tipAt(host, tip, x, y, W, html) {
  tip.innerHTML = html; tip.style.display = 'block';
  const box = host.getBoundingClientRect(), sc = box.width / W;
  let lx = x * sc + 14; if (lx + 320 > box.width) lx = x * sc - 334;
  tip.style.left = Math.max(4, lx) + 'px'; tip.style.top = Math.max(4, y * sc - 20) + 'px';
}
function fingerprintJS(letters) {
  const a = [...letters].map((c) => c.charCodeAt(0) - 65);
  const n = a.length || 1;
  return { x: a.reduce((s, c) => s + LW[c] - LU, 0) / n, y: a.reduce((s, c) => s + LL[c] - LU, 0) / n,
    rare: a.filter((c) => RARE.has(AZ[c])).length / n, E: a.filter((c) => c === 4).length, n: a.length };
}
function orderGain(parts) {
  let t = 0, m = 0;
  parts.forEach((p) => { for (let i = 1; i < p.length; i++) { t += RT.LBG[p[i - 1]][p[i]]; m++; } });
  return m ? t / m : 0;
}
function shuffled(a) { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; }

// ---------- 1a scatter
let scatterUser = null;
function drawScatter() {
  const host = $('rfScatter'), tip = $('rfScatterTip');
  host.querySelectorAll('svg').forEach((s) => s.remove());
  const W = 960, H = 430, ml = 56, mr = 20, mt = 16, mb = 44;
  const fams = Object.keys(FAM_GROUP);
  const pts = [];
  fams.forEach((f) => RT.t1.families[f].scatter.forEach(([x, y]) => pts.push({ f, x, y, g: FAM_GROUP[f] })));
  const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
  const x0 = Math.floor(Math.min(...xs) * 5) / 5, x1 = Math.ceil(Math.max(...xs) * 5) / 5;
  const y0 = Math.floor(Math.min(...ys) * 5) / 5, y1 = Math.ceil(Math.max(...ys) * 5) / 5;
  const X = (v) => ml + (v - x0) / (x1 - x0) * (W - ml - mr), Y = (v) => mt + (1 - (v - y0) / (y1 - y0)) * (H - mt - mb);
  let g = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Scatter of simulated 142-letter strings by fit to word-initial and to letter frequencies"><g class="grid">`;
  for (let v = Math.ceil(x0 * 2) / 2; v <= x1 + 1e-9; v += 0.5) g += `<line x1="${X(v)}" x2="${X(v)}" y1="${mt}" y2="${H - mb}"/>`;
  for (let v = Math.ceil(y0 * 2) / 2; v <= y1 + 1e-9; v += 0.5) g += `<line x1="${ml}" x2="${W - mr}" y1="${Y(v)}" y2="${Y(v)}"/>`;
  g += '</g><g class="ax">';
  for (let v = Math.ceil(x0 * 2) / 2; v <= x1 + 1e-9; v += 0.5) g += `<text x="${X(v)}" y="${H - mb + 16}" text-anchor="middle">${v.toFixed(1)}</text>`;
  for (let v = Math.ceil(y0 * 2) / 2; v <= y1 + 1e-9; v += 0.5) g += `<text x="${ml - 8}" y="${Y(v) + 4}" text-anchor="end">${v.toFixed(1)}</text>`;
  g += `<text x="${(ml + W - mr) / 2}" y="${H - 6}" text-anchor="middle">fit to English word-initial frequencies (bits per letter above a flat alphabet) →</text>`;
  g += `<text transform="translate(14 ${(mt + H - mb) / 2}) rotate(-90)" text-anchor="middle">fit to English letter frequencies →</text></g>`;
  pts.forEach((p) => { g += `<circle cx="${X(p.x).toFixed(1)}" cy="${Y(p.y).toFixed(1)}" r="4" fill="var(--${p.g})" fill-opacity="0.75" stroke="var(--card)" stroke-width="1"/>`; });
  const o = RT.t1.observed, ox = X(o.S_init), oy = Y(o.S_letter);
  const diamond = (cx, cy, r) => `${cx},${cy - r} ${cx + r},${cy} ${cx},${cy + r} ${cx - r},${cy}`;
  g += `<polygon points="${diamond(ox, oy, 9)}" fill="var(--fg)" stroke="var(--card)" stroke-width="2"/>`;
  g += `<text class="lbl" x="${ox - 14}" y="${oy + 4}" text-anchor="end">capitals of Exhibits A–E</text>`;
  Object.values(RT.known || {}).forEach((k) => {
    const kx = X(Math.max(x0, Math.min(x1, k.S_init))), ky = Y(Math.max(y0, Math.min(y1, k.S_letter)));
    g += `<rect x="${kx - 7}" y="${ky - 7}" width="14" height="14" fill="none" stroke="var(--fg)" stroke-width="2.5"/>`;
    g += `<text class="lbl" x="${kx}" y="${ky + 26}" text-anchor="middle">l8vncw: a real Vigenère retrofit (${k.n} letters)</text>`;
  });
  if (scatterUser) {
    const ux = X(Math.max(x0, Math.min(x1, scatterUser.x))), uy = Y(Math.max(y0, Math.min(y1, scatterUser.y)));
    g += `<polygon points="${diamond(ux, uy, 8)}" fill="none" stroke="var(--fg)" stroke-width="2.5"/>`;
    g += `<text class="lbl" x="${ux + 13}" y="${uy + 18}">your string</text>`;
  }
  // centroid labels for the three groups
  [['s1', 'natural word initials', ['natural initials', 'Title Case by strangers']], ['s2', 'English letters', ['English letters / transposition']],
    ['s3', 'cipher output', ['Caesar / affine', 'simple substitution', 'Vigenere', 'Playfair', 'random letters']]].forEach(([cls, lab, fs]) => {
    const cx = fs.reduce((s, f) => s + RT.t1.families[f].S_init_mean, 0) / fs.length, cy = fs.reduce((s, f) => s + RT.t1.families[f].S_letter_mean, 0) / fs.length;
    const lx = cls === 's1' ? X(cx) + 50 : X(cx), ly = cls === 's1' ? Y(cy) + 52 : (cls === 's2' ? Y(cy) - 40 : Y(cy) - 62);
    g += `<text class="lbl" x="${lx}" y="${ly}" text-anchor="middle">${lab}</text>`;
  });
  pts.forEach((p, k) => { g += `<circle class="hit" data-k="${k}" cx="${X(p.x).toFixed(1)}" cy="${Y(p.y).toFixed(1)}" r="6"/>`; });
  g += `<circle class="hit" data-obs="1" cx="${ox}" cy="${oy}" r="13"/>`;
  g += '</svg>';
  host.insertAdjacentHTML('beforeend', g);
  host.querySelectorAll('.hit').forEach((c) => {
    c.addEventListener('mouseenter', () => {
      if (c.dataset.obs) {
        tipAt(host, tip, ox, oy, W, `<b>Capitals of Exhibits A–E</b> (${RT.t1.n} letters)<br>word-initial fit ${o.S_init.toFixed(3)}, letter fit ${o.S_letter.toFixed(3)}<br>rare letters ${pct(o.rare)}, ${o.E} × E`);
        return;
      }
      const p = pts[+c.dataset.k];
      tipAt(host, tip, X(p.x), Y(p.y), W, `<b>${esc(FAM_LABEL[p.f])}</b><br>one simulated 142-letter string<br>word-initial fit ${p.x.toFixed(3)}, letter fit ${p.y.toFixed(3)}`);
    });
    c.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
  });
}
drawScatter();
(() => {
  const o = RT.t1.observed;
  let h = '<tr><th>strings of 142 letters</th><th class="num">rare-letter share</th><th class="num">E per 142</th><th class="num">word-initial fit</th><th class="num">letter fit</th><th class="num wrap">samples as word-initial-like as the capitals</th></tr>';
  h += `<tr class="sel"><td><b>capitals of Exhibits A–E</b></td><td class="num">${pct(o.rare)}</td><td class="num">${o.E}</td><td class="num">${o.S_init.toFixed(3)}</td><td class="num">${o.S_letter.toFixed(3)}</td><td class="num">–</td></tr>`;
  Object.keys(FAM_LABEL).forEach((f) => {
    const d = RT.t1.families[f];
    const fr = d.frac_Sinit_ge_obs;
    h += `<tr><td>${esc(FAM_LABEL[f])}</td><td class="num">${pct(d.rare_mean)}</td><td class="num">${d.E_mean.toFixed(1)}</td><td class="num">${d.S_init_mean.toFixed(3)}</td><td class="num">${d.S_letter_mean.toFixed(3)}</td><td class="num">${fr === 0 ? '0 of 2,000' : pct(fr)}</td></tr>`;
  });
  $('rfT1').innerHTML = h;
  let e = '<tr><th>string</th><th class="num">letters</th><th class="num">rare-letter share</th><th class="num">E</th><th class="num">word-initial fit</th><th class="num">letter fit</th></tr>';
  Object.entries(RT.t1.per_exhibit).forEach(([k, d]) => { e += `<tr><td>${esc(k)}</td><td class="num">${d.n}</td><td class="num">${pct(d.rare)}</td><td class="num">${d.E}</td><td class="num">${d.S_init.toFixed(3)}</td><td class="num">${d.S_letter.toFixed(3)}</td></tr>`; });
  $('rfT1ex').innerHTML = e;
})();

// ---------- tester
const KNOWN_STR = Object.values(RT.known || {}).map((k) => k.string)[0] || '';
const VIG_PT = 'IHAVEBEENREADINGTHISSERIESFORYEARSANDTHISISTHEBESTONESOFARTHEPLOTMOVESFASTANDTHECHARACTERSFEELREALIWILLBUYTHENEXTBOOKASSOONASITCOMESOUT';
function runTester(plot = true) {
  const raw = $('rfIn').value.toUpperCase();
  const parts = raw.split(/\n|\|/).map((s) => s.replace(/[^A-Z]/g, '')).filter((s) => s.length);
  const all = parts.join('');
  if (all.length < 10) { $('rfOut').textContent = 'Enter at least 10 letters.'; return; }
  const f = fingerprintJS(all);
  const arrs = parts.map((p) => [...p].map((c) => c.charCodeAt(0) - 65));
  const g0 = orderGain(arrs);
  let ge = 0; const T = 2000;
  for (let t = 0; t < T; t++) if (orderGain(arrs.map(shuffled)) >= g0) ge++;
  const p = (ge + 1) / (T + 1);
  const fam = RT.t1.families;
  const near = f.x > 0.2 ? 'inside the word-initial range' : (f.y > 0.3 ? 'English-letter-like (transposition or plain text)' : 'cipher-output-like');
  $('rfOut').textContent =
    `${f.n} letters in ${parts.length} group${parts.length > 1 ? 's' : ''}\n` +
    `rare-letter share (E J K N Q U V X Y Z): ${pct(f.rare)}   [word initials ≈ ${pct(fam['natural initials'].rare_mean)}, English letters ≈ ${pct(fam['English letters / transposition'].rare_mean)}, cipher output ≈ ${pct(fam['Vigenere'].rare_mean)}]\n` +
    `E: ${f.E}   word-initial fit ${f.x.toFixed(3)}, letter fit ${f.y.toFixed(3)}  → ${near}\n` +
    `order gain ${g0 >= 0 ? '+' : ''}${g0.toFixed(3)} bits per step, shuffle p = ${p.toFixed(4)} (${T} shuffles)` +
    (f.n < 60 ? '\n(short strings: the order test has little power below ~100 letters)' : '');
  if (plot) { scatterUser = f; drawScatter(); }
}
$('rfGo').addEventListener('click', () => runTester());
$('rfKnown').addEventListener('click', () => { $('rfIn').value = KNOWN_STR; runTester(); });
$('rfEx').addEventListener('click', () => { $('rfIn').value = ['A', 'B', 'C', 'D', 'E'].map((e) => DATA.exhibits[e].review_capitals).join('\n'); runTester(); });
$('rfVig').addEventListener('click', () => {
  const key = Array.from({ length: 7 }, () => Math.floor(Math.random() * 26));
  const ct = [...VIG_PT].map((c, i) => AZ[(c.charCodeAt(0) - 65 + key[i % 7]) % 26]).join('');
  $('rfIn').value = ct.replace(/(.{5})/g, '$1 ').trim();
  runTester();
});
runTester(false);

// ---------- 1b histogram
function drawHist() {
  const host = $('rfHist'), tip = $('rfHistTip');
  host.querySelectorAll('svg').forEach((s) => s.remove());
  const W = 960, H = 300, ml = 48, mr = 20, mt = 30, mb = 44;
  const [r0, r1] = RT.t2.hist_range, F = RT.t2.families;
  const series = [['natural initials', 's1'], ['English letters / transposition', 's2'], ['mimic (word-initial odds, random order)', 's3']];
  const nb = F['natural initials'].hist.length, bw = (r1 - r0) / nb;
  const share = (f) => { const h = F[f].hist, s = h.reduce((a, b) => a + b, 0); return h.map((v) => v / s); };
  const S = series.map(([f]) => share(f));
  const ymax = Math.ceil(Math.max(...S.flat()) * 20) / 20;
  const X = (v) => ml + (v - r0) / (r1 - r0) * (W - ml - mr), Y = (v) => mt + (1 - v / ymax) * (H - mt - mb);
  let g = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Distribution of the order score for natural initials, mimic strings and English letters, with the capitals marked"><g class="grid">`;
  for (let v = 0; v <= ymax + 1e-9; v += 0.05) g += `<line x1="${ml}" x2="${W - mr}" y1="${Y(v)}" y2="${Y(v)}"/>`;
  g += '</g><g class="ax">';
  for (let v = 0; v <= ymax + 1e-9; v += 0.05) g += `<text x="${ml - 6}" y="${Y(v) + 4}" text-anchor="end">${Math.round(v * 100)}%</text>`;
  for (let v = -0.15; v <= 0.151; v += 0.05) g += `<text x="${X(v)}" y="${H - mb + 16}" text-anchor="middle">${v > 0.001 ? '+' : ''}${v.toFixed(2)}</text>`;
  g += `<text x="${(ml + W - mr) / 2}" y="${H - 6}" text-anchor="middle">order score: bits per step gained from the previous capital (five groups of the exhibits' lengths)</text></g>`;
  S.forEach((s, k) => {
    let d = `M${X(r0)},${Y(0)}`;
    s.forEach((v, i) => { d += ` L${X(r0 + i * bw)},${Y(v)} L${X(r0 + (i + 1) * bw)},${Y(v)}`; });
    d += ` L${X(r1)},${Y(0)}`;
    g += `<path d="${d}" fill="none" stroke="var(--${series[k][1]})" stroke-width="2" stroke-linejoin="round"/>`;
  });
  const ox = X(RT.t2.observed_gain);
  g += `<line x1="${ox}" x2="${ox}" y1="${mt - 8}" y2="${H - mb}" stroke="var(--fg)" stroke-width="2"/>`;
  g += `<text class="lbl" x="${ox + 6}" y="${mt - 12}">Exhibits A–E: +${RT.t2.observed_gain.toFixed(3)}</text>`;
  for (let i = 0; i < nb; i++) g += `<rect class="hit" data-i="${i}" x="${X(r0 + i * bw)}" y="${mt}" width="${X(r0 + bw) - X(r0)}" height="${H - mt - mb}"/>`;
  g += '</svg>';
  host.insertAdjacentHTML('beforeend', g);
  host.querySelectorAll('.hit').forEach((c) => {
    c.addEventListener('mouseenter', () => {
      const i = +c.dataset.i, lo = r0 + i * bw;
      tipAt(host, tip, X(lo + bw / 2), Y(Math.max(...S.map((s) => s[i]))), W,
        `<b>score ${lo >= 0 ? '+' : ''}${lo.toFixed(2)} to ${(lo + bw).toFixed(2)}</b><br>` + series.map(([f, cls], k) => `<span class="sw" style="background:var(--${cls});width:10px;height:10px"></span> ${esc(FAM_LABEL[f])}: ${pct(S[k][i])}`).join('<br>'));
    });
    c.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
  });
}
drawHist();
(() => {
  let h = '<tr><th>pair</th><th class="num">times</th><th class="num">gain (bits)</th><th>words in the reviews</th></tr>';
  RT.t2.top_transitions.forEach((t) => { h += `<tr><td class="mono">${t.pair[0]} → ${t.pair[1]}</td><td class="num">${t.n}</td><td class="num">+${t.gain.toFixed(2)}</td><td>${t.ex.map(esc).join('; ')}</td></tr>`; });
  $('rfTrans').innerHTML = h;
  $('rfPerEx').textContent = Object.entries(RT.t2.per_exhibit).map(([e, v]) => `${e} p = ${v.p.toFixed(3)}`).join(', ');
})();

// ---------- 1c battery
(() => {
  const t3 = RT.t3; if (!t3) return;
  const names = Object.keys(t3.table);
  let h = '<tr><th>method</th>' + names.map((n) => `<th class="num">${esc(n)}<br><span class="small">${t3.table[n].n} letters</span></th>`).join('') + '</tr>';
  t3.methods.forEach((m) => {
    h += `<tr><td>${esc(nice(m))}</td>`;
    names.forEach((n) => {
      const v = t3.table[n].methods[m];
      if (!v) { h += '<td class="num small">–</td>'; return; }
      const strong = v.pct >= 95;
      h += `<td class="num" title="best score ${v.score} (controls: median ${v.ctrl_p50}, 99th percentile ${v.ctrl_p99}); ${esc(v.key || '')}">${strong ? '<b>' : ''}${Math.round(v.pct)}${strong ? '</b>' : ''}</td>`;
    });
    h += '</tr>';
  });
  $('rfT3').innerHTML = h;
  $('rfKeys').textContent = t3.keys_tried.join(', ');
  const L = t3.lengths;
  let p = '<tr><th>planted with ↓ · string length →</th>' + L.map((n) => `<th class="num">${n}</th>`).join('') + '</tr>';
  const fams = [...new Set(L.flatMap((n) => Object.keys(t3.power[n] || {})))];
  fams.forEach((f) => {
    p += `<tr><td>${esc(nice(f))}</td>` + L.map((n) => { const v = (t3.power[n] || {})[f]; return `<td class="num">${v ? Math.round(v.detected * 100) + '%' : '–'}</td>`; }).join('') + '</tr>';
  });
  $('rfPower').innerHTML = p;
})();

// ---------- 1d fluency
function drawLM() {
  const host = $('rfLM'), tip = $('rfLMTip'), lm = RT.lm;
  host.querySelectorAll('svg').forEach((s) => s.remove());
  if (!lm) { host.insertAdjacentHTML('beforeend', '<p class="small">Fluency results not yet computed.</p>'); return; }
  const rows = [];
  const S = lm.sets;
  const mxTexts = DATA.reviews.filter((r) => r.share > 0.5).map((r) => r.text);
  rows.push({ lab: 'Amazon reviews, random', cls: 's1', vals: S['Amazon reviews (random, 20-60 words)'].values.map((v) => ({ v })) });
  rows.push({ lab: 'Amazon, Title Case by strangers', cls: 's1', vals: S['Amazon reviews typed in Title Case by strangers'].values.map((v) => ({ v })) });
  rows.push({ lab: 'G. Maxwell, sentence-case (OCR)', cls: 's1', bold: true, vals: S['Maxwell account, sentence-case reviews (OCR)'].values.map((v) => ({ v })) });
  rows.push({ lab: 'G. Maxwell, Title Case', cls: 's1', bold: true, vals: S['Maxwell account, Title-Case reviews (7)'].values.map((v, i) => ({ v, t: mxTexts[i] })) });
  const kinds = [['real capitals', 'model, around the real capitals'], ['transposition (English letters)', 'model, around a transposition'],
    ['mimic (word-initial odds, random order)', 'model, around a mimic'], ['simple substitution', 'model, around a substitution'],
    ['Vigenere', 'model, around a Vigenère output'], ['random letters', 'model, around random letters']];
  kinds.forEach(([k, lab]) => rows.push({ lab, cls: 'muted', vals: lm.retrofits.filter((r) => r.kind === k && r.ok).map((r) => ({ v: r.bits_per_word, t: r.text, tg: r.target, e: r.exhibit })) }));
  const W = 960, rh = 30, ml = 250, mr = 20, mt = 10, mb = 40, H = mt + mb + rows.length * rh;
  const all = rows.flatMap((r) => r.vals.map((x) => x.v));
  const x0 = Math.floor(Math.min(...all)), x1 = Math.ceil(Math.max(...all));
  const X = (v) => ml + (v - x0) / (x1 - x0) * (W - ml - mr);
  let g = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Bits per word for real reviews and for model-written retrofits"><g class="grid">`;
  for (let v = x0; v <= x1; v++) g += `<line x1="${X(v)}" x2="${X(v)}" y1="${mt}" y2="${H - mb}"/>`;
  g += '</g><g class="ax">';
  for (let v = x0; v <= x1; v++) g += `<text x="${X(v)}" y="${H - mb + 16}" text-anchor="middle">${v}</text>`;
  g += `<text x="${(ml + W - mr) / 2}" y="${H - 6}" text-anchor="middle">bits per word under Qwen2.5-1.5B (lower reads more easily)</text>`;
  rows.forEach((r, i) => { g += `<text x="${ml - 10}" y="${mt + i * rh + rh / 2 + 4}" text-anchor="end" style="fill:var(--fg);font-weight:${r.bold ? 700 : 400}">${esc(nice(r.lab))} (${r.vals.length})</text>`; });
  g += '</g>';
  const dots = [];
  rows.forEach((r, i) => {
    const cy = mt + i * rh + rh / 2;
    const vs = r.vals.map((x) => x.v).sort((a, b) => a - b), med = vs[Math.floor(vs.length / 2)];
    r.vals.forEach((x, j) => {
      const jit = r.vals.length > 12 ? ((j * 7919) % 17 - 8) * 0.9 : 0;
      dots.push({ x: X(x.v), y: cy + jit, d: x, r, cls: r.cls });
    });
    g += `<line x1="${X(med)}" x2="${X(med)}" y1="${cy - 11}" y2="${cy + 11}" stroke="var(--fg)" stroke-width="2"/>`;
  });
  dots.forEach((p) => { g += `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="4" fill="var(--${p.cls})" fill-opacity="0.8" stroke="var(--card)" stroke-width="1"/>`; });
  dots.forEach((p, k) => { g += `<circle class="hit" data-k="${k}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="7"/>`; });
  g += '</svg>';
  host.insertAdjacentHTML('beforeend', g);
  host.querySelectorAll('.hit').forEach((c) => {
    c.addEventListener('mouseenter', () => {
      const p = dots[+c.dataset.k];
      let h = `<b>${esc(p.r.lab)}</b>: ${p.d.v.toFixed(2)} bits/word`;
      if (p.d.tg) h += `<br><span class="mono small">target ${esc(p.d.tg)} (exhibit ${p.d.e} length)</span>`;
      if (p.d.t) h += `<br><span class="small">${esc(p.d.t.slice(0, 220))}${p.d.t.length > 220 ? '…' : ''}</span>`;
      tipAt(host, tip, p.x, p.y, W, h);
    });
    c.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
  });
}
drawLM();
(() => {
  const lm = RT.lm; if (!lm) return;
  const kinds = [...new Set(lm.retrofits.map((r) => r.kind))];
  const show = (k) => {
    document.querySelectorAll('#rfRtTabs button').forEach((b) => b.classList.toggle('on', b.dataset.k === k));
    const rs = lm.retrofits.filter((r) => r.kind === k);
    $('rfRtHead').textContent = `Written by the model around ${k === 'real capitals' ? 'the real capitals' : 'a ' + nice(k) + ' string'}, one per exhibit length`;
    $('rfRtText').innerHTML = rs.map((r) => {
      const t = esc(r.text).replace(/(^|[^A-Za-z'])([A-Z])/g, '$1<span class="c ini">$2</span>');
      return `<p><span class="mono small">${esc(r.target)}</span> <span class="small">· ${r.bits_per_word.toFixed(2)} bits/word${r.ok ? '' : ' · constraint not met'}</span><br>${t}</p>`;
    }).join('');
  };
  kinds.forEach((k) => { const b = document.createElement('button'); b.textContent = nice(k); b.dataset.k = k; b.onclick = () => show(k); $('rfRtTabs').appendChild(b); });
  show(kinds.includes('Vigenere') ? 'Vigenere' : kinds[0]);
})();
