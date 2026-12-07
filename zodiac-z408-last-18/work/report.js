(() => {
  'use strict';
  const D = JSON.parse(document.getElementById('zdata').textContent);
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const N = 408, BODY = 390, W = 17;
  const CYC = D.cycles;

  // ---------- theme toggle + hover tooltip
  $('#themebtn').addEventListener('click', () => {
    const r = document.documentElement; const cur = r.getAttribute('data-theme');
    const dark = cur ? cur === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    r.setAttribute('data-theme', dark ? 'light' : 'dark');
  });
  const tip = $('#tip');
  document.addEventListener('mousemove', e => {
    const t = e.target.closest('[data-tip]');
    if (!t) { tip.style.display = 'none'; return; }
    tip.textContent = t.getAttribute('data-tip'); tip.style.display = 'block';
    const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8);
    const y = e.clientY + 16 + tip.offsetHeight > innerHeight ? e.clientY - tip.offsetHeight - 10 : e.clientY + 16;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  });

  // ---------- the grid
  const C = D.cipher, P = D.plain, KEY = D.key;
  const grid = $('#grid');
  const cells = [];
  for (let i = 0; i < N; i++) {
    if (i % W === 0) {
      const r = i / W;
      if (r === 8 || r === 16) { const sep = document.createElement('div'); sep.className = 'gsep'; sep.textContent = `— part ${r / 8 + 1} —`; grid.appendChild(sep); }
      const rl = document.createElement('div'); rl.className = 'grl'; rl.textContent = r + 1; grid.appendChild(rl);
    }
    const d = document.createElement('div');
    d.className = 'gc' + (i >= BODY ? ' last' : '');
    d.innerHTML = `<span class="zfont gg">${esc(C[i])}</span><span class="gl">${P[i]}</span>`;
    d.dataset.i = i;
    grid.appendChild(d); cells.push(d);
  }
  const info = $('#ginfo');
  const mode = () => document.querySelector('input[name=gmode]:checked').value;
  const showLetters = () => $('#gletters').checked;
  function clear() { cells.forEach(c => { c.classList.remove('s1', 's2', 's3', 'dim', 'ok', 'bad', 'pick', 'sel'); c.style.removeProperty('--a'); }); }
  function rc(i) { return `row ${Math.floor(i / W) + 1}, col ${i % W + 1}`; }
  let selected = null;
  function paint() {
    clear();
    grid.classList.toggle('noletters', !showLetters());
    const m = mode();
    if (m === 'pull') {
      // same-column sources for every last-row symbol; the staircase path stronger
      const path = new Set(D.chain.map(([r, c]) => (r - 1) * W + (c - 1)));
      for (let c = 0; c < W; c++) {
        const t = 23 * W + c;
        for (let r = 0; r < 23; r++) if (C[r * W + c] === C[t]) cells[r * W + c].classList.add(path.has(r * W + c) ? 's2' : 's1');
      }
      info.innerHTML = `Orange: the 7-column "staircase" — row 24's columns 6–12 (<span class="zfont zi">${esc(C.slice(23 * W + 5, 23 * W + 12))}</span>) each repeat the symbol in the same column one row higher up the stair, rows 11 → 8. Blue: every other place where a symbol of row 24 already sits in the same column. Click a cell of the last 18 for its sources.`;
    } else if (m === 'free') {
      if (selected === null) info.innerHTML = 'Click one of the last 18 symbols (orange outline) to see which earlier symbols it was most likely copied from (copy model, any position).';
    } else if (m === 'cycle') {
      D.cyc.forEach((v, i) => { if (v === 1) cells[i].classList.add('ok'); else if (v === 0) cells[i].classList.add('bad'); });
      info.innerHTML = 'Green: the homophone is the next one in that letter\'s cycle (E: <span class="zfont zi">ZpW+6NE</span>, I: <span class="zfont zi">9PUk</span>, T: <span class="zfont zi">HI5L</span> …). Red: the cycle is broken. Parts 1 and 2 follow the cycles almost perfectly; from row 18 on the Zodiac stopped cycling, so the cycle test cannot single out the last 18.';
    } else if (m === 'compose') {
      info.innerHTML = 'Compose mode: click any cells to build your own 18-symbol filler the way the copy hypothesis says the Zodiac did. The result is compared with the real last 18 below.';
      composeShow();
    } else {
      info.innerHTML = 'Click any symbol to see its letter and where else it occurs. The last 18 symbols are outlined in orange.';
    }
    if (selected !== null) select(selected, true);
  }
  function select(i, keep) {
    if (!keep) { clear(); grid.classList.toggle('noletters', !showLetters()); }
    selected = i; cells[i].classList.add('sel');
    const s = C[i], L = KEY[s];
    let h = `<b>${rc(i)}</b> (position ${i + 1}): <span class="zfont zi">${esc(s)}</span> = <b>${L}</b>. Homophones of ${L}: <span class="zfont zi">${esc(D.homs[L].join(' '))}</span>.`;
    if (i >= BODY) {
      const t = i - BODY;
      const fr = D.copymap.free[t], co = D.copymap.column[t];
      const src = (arr) => arr.length ? arr.map(x => `row ${x.row} col ${x.col} (“${esc(D.plain.slice(Math.max(0, x.pos - 4), x.pos + 3))}” around <b>${x.pt}</b>) ${(x.p * 100).toFixed(0)}%`).join('; ') : 'none';
      h += `<br><b>Copy model, any position:</b> ${src(fr.sources)}; not copied ${(fr.p_random * 100).toFixed(0)}%.`;
      h += `<br><b>Copy model, same column only:</b> ${src(co.sources)}; not copied ${(co.p_random * 100).toFixed(0)}%.`;
      const m = mode();
      fr.sources.forEach(x => cells[x.pos - 1].classList.add(m === 'pull' ? 's3' : 's2'));
      co.sources.forEach(x => cells[x.pos - 1].classList.add('s3'));
    } else {
      const same = []; for (let j = 0; j < N; j++) if (j !== i && C[j] === s) { same.push(j); cells[j].classList.add('s1'); }
      h += ` It occurs ${same.length + 1} times in all.`;
    }
    info.innerHTML = h;
  }
  grid.addEventListener('click', e => {
    const c = e.target.closest('.gc'); if (!c) return;
    const i = +c.dataset.i;
    if (mode() === 'compose') { compose.push(i); composeShow(); return; }
    if (selected === i) { selected = null; paint(); return; }
    selected = null; paint(); select(i, true);
  });
  document.querySelectorAll('input[name=gmode]').forEach(r => r.addEventListener('change', () => { selected = null; paint(); }));
  $('#gletters').addEventListener('change', paint);

  // ---------- compose mode
  let compose = [];
  const cOut = $('#composeOut');
  function composeShow() {
    if (!cOut) return;
    const syms = compose.map(i => C[i]).join('');
    const letters = compose.map(i => P[i]).join('');
    let same = 0; for (let k = 0; k < Math.min(18, compose.length); k++) if (C[compose[k]] === D.last[k]) same++;
    cOut.innerHTML = compose.length ? `<span class="zfont zi">${esc(syms)}</span> → <b class="mono">${letters}</b> (${compose.length} symbols; ${same} match the real last 18 in place). Sources: ${compose.map(i => rc(i) + (i >= BODY ? ' (itself: no source above)' : '')).join('; ')}` : '<span class="small">Nothing yet: switch to compose mode and click cells.</span>';
    cells.forEach(c => c.classList.remove('pick')); compose.forEach(i => cells[i].classList.add('pick'));
  }
  $('#composeClear') && $('#composeClear').addEventListener('click', () => { compose = []; composeShow(); });
  $('#composeReal') && $('#composeReal').addEventListener('click', () => {
    // the pull-down reconstruction: same-column source nearest above for each last-row symbol, real symbol where none exists
    compose = D.pulldown.slice(); composeShow();
  });
  paint();

  // ---------- reading tester
  const TL = D.lastp;
  const pat = D.pattern; // class index per position
  function binom(n, k, p) { let c = 1; for (let i = 0; i < k; i++) c = c * (n - i) / (i + 1); return c * Math.pow(p, k) * Math.pow(1 - p, n - k); }
  function testReading() {
    const raw = $('#tin').value.toUpperCase().replace(/[^A-Z]/g, '');
    const out = $('#tout');
    if (!raw) { out.innerHTML = '<span class="small">Type a proposed reading.</span>'; return; }
    const r = raw.slice(0, 18);
    let rows = [];
    // 1. slips vs Z408 key
    let diff = '', ham = 0;
    for (let i = 0; i < 18; i++) {
      const a = TL[i], b = r[i] || '·';
      if (a === b) diff += `<span>${b}</span>`; else { diff += `<span class="dx" title="key gives ${a}">${b}</span>`; ham++; }
    }
    const pk = binom(18, ham, 0.02);
    rows.push(`<b>Letters that disagree with the Z408 key</b> (EBEORIETEMETHHPITI): <span class="mono">${diff}</span> → <b>${ham}</b> of 18. ${ham === 0 ? 'No slips needed: this is the key reading.' : `With the Zodiac's slip rate (about 2% of symbols) the chance of ${ham} or more slips in 18 symbols is ${(() => { let s = 0; for (let k = ham; k <= 18; k++) s += binom(18, k, 0.02); return s < 1e-4 ? s.toExponential(1) : s.toFixed(4); })()}.`}`);
    if (raw.length !== 18) rows.push(`<span class="warnbox">Your reading has ${raw.length} letters; the cipher has 18 symbols here (17 if the first E is counted as the end of AFTERLIFE).</span>`);
    // 2. anagram
    const cnt = s => { const c = {}; for (const ch of s) c[ch] = (c[ch] || 0) + 1; return c; };
    const a = cnt(TL), b = cnt(raw);
    const extra = [], missing = [];
    for (const k of Object.keys({ ...a, ...b }).sort()) { const d = (b[k] || 0) - (a[k] || 0); if (d > 0) extra.push(k.repeat(d)); if (d < 0) missing.push(k.repeat(-d)); }
    rows.push(`<b>As an anagram</b> of EBEORIETEMETHHPITI: ${!extra.length && !missing.length ? '<b>exact anagram</b> (but see the anagram section: thousands of word strings are)' : `needs <b>${extra.join('') || '—'}</b> that the cipher does not have and leaves <b>${missing.join('') || '—'}</b> unused`}.`);
    // 3. free key pattern
    if (r.length === 18) {
      const map = {}, own = {}; let hom = true, simple = true;
      for (let i = 0; i < 18; i++) { const k = pat[i]; if (k in map) { if (map[k] !== r[i]) hom = false; } else map[k] = r[i]; }
      for (const k in map) { if (map[k] in own && own[map[k]] !== k) simple = false; own[map[k]] = k; }
      rows.push(`<b>Fresh key (ignore the Z408 key)</b>: the symbol pattern needs letters 1=9, 3=11 and 8=17. ${hom ? (simple ? 'Your reading fits as a simple substitution.' : 'Your reading fits as a homophonic substitution.') : 'Your reading does not fit the repeats.'} About ${D.phrate} English 18-letter stretches fit homophonically, so a fit alone proves nothing.`);
    }
    // 4. symbols needed
    rows.push(`<b>Z408 symbols for your reading</b> (homophones in cycle order): <span class="zfont zi">${esc(encode(raw, 'first'))}</span>; real last 18: <span class="zfont zi">${esc(D.last)}</span>`);
    out.innerHTML = rows.map(x => `<div style="margin:4px 0">${x}</div>`).join('');
  }
  $('#tin').addEventListener('input', testReading);
  document.querySelectorAll('[data-try]').forEach(b => b.addEventListener('click', () => { $('#tin').value = b.dataset.try; testReading(); }));
  testReading();

  // ---------- encoder / decoder
  function encode(text, how) {
    const pos = {}; let out = '';
    for (const ch of text.toUpperCase()) {
      if (!/[A-Z]/.test(ch)) continue;
      const h = (CYC[ch] ? CYC[ch].split('') : D.homs[ch]) || null;
      if (!h || !h.length) { out += '?'; continue; }
      if (how === 'random') out += h[Math.floor(Math.random() * h.length)];
      else { const k = pos[ch] || 0; out += h[k % h.length]; pos[ch] = k + 1; }
    }
    return out;
  }
  function doEncode() {
    const how = $('#ehow').value;
    const s = encode($('#ein').value, how);
    $('#eout').innerHTML = `<span class="zfont eline">${esc(s)}</span><div class="small mono">font codes: ${esc(s)}</div>`;
  }
  $('#ein').addEventListener('input', doEncode); $('#ehow').addEventListener('change', doEncode); $('#eagain').addEventListener('click', doEncode);
  doEncode();
  const pal = $('#dPalette');
  D.symbols.forEach(s => { const b = document.createElement('button'); b.className = 'pbtn zfont'; b.textContent = s; b.title = `${s} = ${KEY[s]}`; b.addEventListener('click', () => { $('#din').value += s; doDecode(); }); pal.appendChild(b); });
  function doDecode() {
    const s = $('#din').value.replace(/\s/g, '');
    const k = $('#dkey').value === 'z340' ? D.key340 : KEY;
    let out = '';
    for (const ch of s) out += k[ch] || '?';
    $('#dglyph').innerHTML = `<span class="zfont eline">${esc(s)}</span>`;
    $('#dout').textContent = out;
  }
  $('#din').addEventListener('input', doDecode); $('#dkey').addEventListener('change', doDecode);
  $('#dclear').addEventListener('click', () => { $('#din').value = ''; doDecode(); });
  $('#dlast').addEventListener('click', () => { $('#din').value = D.last; doDecode(); });
  doDecode();

  // ---------- self test (used by the builder's headless check)
  const st = $('#selftest');
  if (st) {
    const ok = encode('EBEORIETEMETHHPITI', 'first').length === 18 && D.last.split('').map(s => KEY[s]).join('') === 'EBEORIETEMETHHPITI' && cells.length === 408;
    st.textContent = ok ? 'SELFTEST OK' : 'SELFTEST FAIL';
  }
})();
