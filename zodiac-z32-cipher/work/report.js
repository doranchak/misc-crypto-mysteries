// Z32 report: visualizer, key editor / decoder, encoder, charts. Reads window.DATA.
(function () {
  'use strict';
  const D = window.DATA;
  const $ = (s, r) => (r || document).querySelector(s);
  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const AL = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const Z32 = D.z32;
  const GLYPHS = [...new Set(Z32)];
  const tip = $('#tip');
  function showTip(ev, html) { tip.innerHTML = html; tip.style.display = 'block'; const x = ev.clientX + 14, y = ev.clientY + 14; tip.style.left = Math.min(x, innerWidth - tip.offsetWidth - 8) + 'px'; tip.style.top = Math.min(y, innerHeight - tip.offsetHeight - 8) + 'px'; }
  function hideTip() { tip.style.display = 'none'; }
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const gname = g => D.glyphName[g] || g;
  const guni = g => D.uni[g] || g;

  // theme toggle
  $('#themebtn').addEventListener('click', () => {
    const r = document.documentElement; const cur = r.getAttribute('data-theme');
    const dark = cur ? cur === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    r.setAttribute('data-theme', dark ? 'light' : 'dark');
    drawCharts();
  });

  // ------------------------------------------------------------ groups / tie rules
  const RULES = {
    none: { name: 'no grouping', groups: [] },
    squares: { name: '■ = ◪ (both solved keys)', groups: [['#', '%']] },
    filled: { name: 'all filled glyphs (■ ▲ ◪)', groups: [['#', '8', '%']] },
    shapes: { name: 'shape families (△▲, ■◪, O⊙⊕Ω)', groups: [['9', '8'], ['#', '%'], ['O', '6', 'z', '?']] },
    shared: { name: 'pairs shared by both keys (■◪, ꓘP, TX)', groups: [['#', '%'], ['k', 'P'], ['T', 'X']] },
    symbols: { name: 'all 9 non-letter glyphs', groups: [D.nonLatin] },
    z408: { name: 'Z408 homophone groups', groups: D.groups408 },
    z340: { name: 'Z340 homophone groups', groups: D.groups340 },
  };
  function ruleGroups(rule) {
    return RULES[rule].groups.map(g => g.filter(x => Z32.includes(x))).filter(g => g.length > 1);
  }
  const GCOL = ['#257de0', '#f47230', '#00b894', '#a05bd5', '#d4a000', '#e0457b', '#5b8c00', '#0097a7', '#8d6e63', '#7c4dff', '#ef6c00', '#2e7d32', '#ad1457', '#455a64', '#6d4c41', '#00838f'];

  // ------------------------------------------------------------ visualizer
  const vSel = $('#vRead'), vRule = $('#vRule'), vOrder = $('#vOrder');
  const readings = [];
  readings.push({ id: 'none', name: 'glyph codes only', letters: null });
  readings.push({ id: 'k408', name: 'Z408 key', letters: Z32.split('').map(g => D.k408[g] || '?') });
  readings.push({ id: 'k340', name: 'Z340 key', letters: Z32.split('').map(g => D.k340[g] || '?') });
  readings.push({ id: 'custom', name: 'custom key (editor below)', letters: null });
  D.hyps.forEach(h => (h.top || []).slice(0, 5).forEach((c, i) => {
    if (c.pt && c.pt.length === 32) readings.push({ id: h.id + '_' + i, name: `${h.id} #${i + 1}: ${c.seg}`, letters: c.pt.split(''), hid: h.id });
  }));
  readings.forEach((r, i) => { const o = el('option', null, r.name); o.value = i; vSel.appendChild(o); });
  Object.entries(RULES).forEach(([k, v]) => { const o = el('option', null, v.name); o.value = k; vRule.appendChild(o); });
  vRule.value = 'squares';
  D.orders.forEach((o, i) => { const op = el('option', null, o.name); op.value = i; vOrder.appendChild(op); });
  let selGlyph = null;

  function customLetters() { return Z32.split('').map(g => (KEY[g] || '·')); }

  function drawViz() {
    const host = $('#vGrid'); host.innerHTML = '';
    const r = readings[+vSel.value];
    let letters = r.id === 'custom' ? customLetters() : r.letters;
    const order = D.orders[+vOrder.value];
    const gr = ruleGroups(vRule.value); const gmap = {};
    gr.forEach((g, i) => g.forEach(x => { gmap[x] = i; }));
    const rows = [Z32.slice(0, 17), Z32.slice(17)];
    let pos = 0;
    rows.forEach((row) => {
      const line = el('div', 'zrow');
      row.split('').forEach((g) => {
        const i = pos++;
        const cell = el('div', 'zcell');
        const gl = el('div', 'zfont zg', g);
        if (g in gmap) { cell.style.boxShadow = `inset 0 -4px 0 ${GCOL[gmap[g] % GCOL.length]}`; }
        if (selGlyph === g) cell.classList.add('sel');
        cell.appendChild(gl);
        const L = el('div', 'zl', letters ? letters[i] : ' ');
        cell.appendChild(L);
        const n = el('div', 'zn', order ? String(order.rank[i] + 1) : String(i + 1));
        cell.appendChild(n);
        cell.addEventListener('mousemove', ev => showTip(ev, `<b>#${i + 1}</b> ${esc(gname(g))} <span class="mono">(${esc(g)})</span><br>Z408 key: <b>${D.k408[g] || '—'}</b> · Z340 key: <b>${D.k340[g] || '—'}</b>` + (order ? `<br>read ${order.rank[i] + 1}th in “${esc(order.name)}”` : '') + (g in gmap ? `<br>grouped with ${gr[gmap[g]].map(x => esc(guni(x))).join(' ')}` : '')));
        cell.addEventListener('mouseleave', hideTip);
        cell.addEventListener('click', () => { selGlyph = selGlyph === g ? null : g; drawViz(); });
        line.appendChild(cell);
      });
      host.appendChild(line);
    });
    // reading in order
    let out = '';
    if (letters && order) { const inv = []; order.rank.forEach((rk, i) => { inv[rk] = i; }); out = inv.map(i => letters[i]).join(''); }
    else if (letters) out = letters.join('');
    $('#vOut').textContent = out ? out : '(choose a reading to see letters)';
    const leg = $('#vLegend'); leg.innerHTML = '';
    gr.forEach((g, i) => { const s = el('span'); s.innerHTML = `<span class="sw" style="background:${GCOL[i % GCOL.length]}"></span>${g.map(x => esc(guni(x))).join(' ')}`; leg.appendChild(s); });
    if (!gr.length) leg.textContent = 'No glyphs tied under this rule.';
  }
  [vSel, vRule, vOrder].forEach(x => x.addEventListener('change', drawViz));

  // ------------------------------------------------------------ key editor
  const KEY = {};
  const kHost = $('#keyGrid');
  const kInputs = {};
  GLYPHS.forEach(g => {
    const c = el('div', 'keycell');
    c.appendChild(el('div', 'zfont kg', g));
    const inp = el('input'); inp.type = 'text'; inp.maxLength = 1; inp.dataset.g = g;
    inp.addEventListener('input', () => { setKey(g, inp.value.toUpperCase()); });
    kInputs[g] = inp; c.appendChild(inp);
    c.appendChild(el('div', 'cnt', `×${Z32.split(g).length - 1}`));
    c.addEventListener('mousemove', ev => showTip(ev, `${esc(gname(g))}<br>Z408: <b>${D.k408[g] || '—'}</b> · Z340: <b>${D.k340[g] || '—'}</b>`));
    c.addEventListener('mouseleave', hideTip);
    kHost.appendChild(c);
  });
  function tiedWith(g) {
    const rule = $('#kTie').value; const out = new Set([g]);
    ruleGroups(rule).forEach(gr => { if (gr.includes(g)) gr.forEach(x => out.add(x)); });
    return [...out];
  }
  function setKey(g, L) {
    L = AL.includes(L) ? L : '';
    tiedWith(g).forEach(x => { KEY[x] = L; kInputs[x].value = L; });
    refreshKey();
  }
  function loadKey(src) {
    GLYPHS.forEach(g => {
      let L = '';
      if (src === '408') L = D.k408[g] || '';
      else if (src === '340') L = D.k340[g] || '';
      else if (src === 'agree') L = (D.k408[g] && D.k408[g] === D.k340[g]) ? D.k408[g] : '';
      KEY[g] = L; kInputs[g].value = L;
    });
    refreshKey();
  }
  function shiftKey(d, atbash) {
    GLYPHS.forEach(g => { const L = KEY[g]; if (!L) return; let x = L.charCodeAt(0) - 65; if (atbash) x = 25 - x; x = (x + d + 26) % 26; KEY[g] = AL[x]; kInputs[g].value = AL[x]; });
    refreshKey();
  }
  function refreshKey() {
    const order = D.orders[+$('#kOrder').value];
    const letters = customLetters();
    let s = letters.join('');
    if (order) { const inv = []; order.rank.forEach((rk, i) => { inv[rk] = i; }); s = inv.map(i => letters[i]).join(''); }
    $('#kOut').textContent = s;
    const used = {}; GLYPHS.forEach(g => { if (KEY[g]) (used[KEY[g]] = used[KEY[g]] || []).push(guni(g)); });
    $('#kInfo').textContent = `${GLYPHS.filter(g => KEY[g]).length} of ${GLYPHS.length} glyph types keyed` + (Object.keys(used).length ? ' · ' + Object.entries(used).filter(([, v]) => v.length > 1).map(([k, v]) => `${k} = ${v.join(' ')}`).join(', ') : '');
    if (vSel && readings[+vSel.value].id === 'custom') drawViz();
  }
  D.orders.forEach((o, i) => { const op = el('option', null, o.name); op.value = i; $('#kOrder').appendChild(op); });
  Object.entries(RULES).forEach(([k, v]) => { const o = el('option', null, v.name); o.value = k; $('#kTie').appendChild(o); });
  $('#kOrder').addEventListener('change', refreshKey);
  $('#k408').addEventListener('click', () => loadKey('408'));
  $('#k340').addEventListener('click', () => loadKey('340'));
  $('#kAgree').addEventListener('click', () => loadKey('agree'));
  $('#kClear').addEventListener('click', () => loadKey('clear'));
  $('#kPlus').addEventListener('click', () => shiftKey(1));
  $('#kMinus').addEventListener('click', () => shiftKey(-1));
  $('#kAtbash').addEventListener('click', () => shiftKey(0, true));
  $('#kCand').addEventListener('change', () => {
    const r = readings[+$('#kCand').value]; if (!r || !r.letters) return;
    GLYPHS.forEach(g => { KEY[g] = r.letters[Z32.indexOf(g)]; kInputs[g].value = KEY[g]; });
    refreshKey();
  });
  readings.forEach((r, i) => { if (r.letters && r.id !== 'k408' && r.id !== 'k340') { const o = el('option', null, r.name); o.value = i; $('#kCand').appendChild(o); } });

  // ------------------------------------------------------------ encoder / decoder
  function homophones(keyName) {
    const k = keyName === '408' ? D.k408 : D.k340; const order = keyName === '408' ? D.order408 : D.order340;
    const g = {}; order.forEach(s => { if (k[s]) (g[k[s]] = g[k[s]] || []).push(s); });
    return g;
  }
  function encode() {
    const kn = $('#eKey').value; const H = homophones(kn); const other = homophones(kn === '408' ? '340' : '408');
    const txt = $('#eIn').value.toUpperCase().replace(/[^A-Z]/g, '');
    const cnt = {}; let out = ''; const miss = new Set();
    for (const ch of txt) {
      let hs = H[ch]; if (!hs) { hs = other[ch]; miss.add(ch); }
      if (!hs) { out += '?'; continue; }
      const mode = $('#eMode').value;
      const i = mode === 'cycle' ? (cnt[ch] = (cnt[ch] || 0) + 1) - 1 : Math.floor(Math.random() * hs.length);
      out += hs[i % hs.length];
    }
    $('#eCodes').value = out;
    const host = $('#eGlyphs'); host.innerHTML = '';
    for (let i = 0; i < out.length; i += 17) host.appendChild(el('div', 'zfont eline', out.slice(i, i + 17)));
    $('#eNote').textContent = (miss.size ? `No ${kn === '408' ? 'Z408' : 'Z340'} homophone for ${[...miss].join(', ')}: borrowed from the other key. ` : '') + `${out.length} symbols, ${new Set(out).size} distinct.`;
    decode();
  }
  function decode() {
    const src = $('#dKey').value; const s = $('#dIn').value || $('#eCodes').value;
    const k = src === '408' ? D.k408 : src === '340' ? D.k340 : KEY;
    $('#dOut').textContent = [...s].map(g => (k[g] || '·')).join('');
    const host = $('#dGlyphs'); host.innerHTML = '';
    for (let i = 0; i < s.length; i += 17) host.appendChild(el('div', 'zfont eline', s.slice(i, i + 17)));
  }
  $('#eIn').addEventListener('input', encode); $('#eKey').addEventListener('change', encode); $('#eMode').addEventListener('change', encode);
  $('#dIn').addEventListener('input', decode); $('#dKey').addEventListener('change', decode);
  $('#dZ32').addEventListener('click', () => { $('#dIn').value = Z32; decode(); });
  const pal = $('#dPalette');
  [...new Set(Object.keys(D.k408).concat(Object.keys(D.k340), GLYPHS))].sort().forEach(g => {
    const b = el('button', 'zfont pbtn', g); b.title = gname(g) + ` (${g})`;
    b.addEventListener('click', () => { $('#dIn').value += g; decode(); }); pal.appendChild(b);
  });

  // ------------------------------------------------------------ charts
  const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  function svgEl(t, a) { const e = document.createElementNS('http://www.w3.org/2000/svg', t); for (const k in a) e.setAttribute(k, a[k]); return e; }

  // strip chart: rows with null dots (gray), planted dots (series-3), Z32 dot (series-1)
  function stripChart(host, rows, opts) {
    host.innerHTML = '';
    const W = Math.max(640, host.clientWidth || 900), lab = opts.labelW || 230, R = 24, top = 26, H = top + rows.length * R + 34;
    const vals = rows.flatMap(r => [...(r.nulls || []), ...(r.planted || []), r.z32].filter(v => v != null));
    let lo = Math.min(...vals, opts.ref != null ? opts.ref : Infinity), hi = Math.max(...vals, opts.ref != null ? opts.ref : -Infinity);
    lo = Math.floor(lo / 20) * 20; hi = Math.ceil(hi / 20) * 20;
    const x = v => lab + (v - lo) / (hi - lo) * (W - lab - 20);
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': opts.aria });
    for (let t = lo; t <= hi; t += 20) {
      svg.appendChild(svgEl('line', { x1: x(t), x2: x(t), y1: top - 6, y2: H - 28, class: 'ax' }));
      const tx = svgEl('text', { x: x(t), y: H - 12, 'text-anchor': 'middle' }); tx.textContent = t; svg.appendChild(tx);
    }
    if (opts.ref != null) {
      svg.appendChild(svgEl('line', { x1: x(opts.ref), x2: x(opts.ref), y1: top - 10, y2: H - 28, stroke: css('--text-2'), 'stroke-width': 1.5 }));
      const tx = svgEl('text', { x: x(opts.ref) + 4, y: top - 12 }); tx.textContent = opts.refLabel; svg.appendChild(tx);
    }
    rows.forEach((r, i) => {
      const y = top + i * R + R / 2;
      const t = svgEl('text', { x: lab - 8, y: y + 4, 'text-anchor': 'end', class: 'rowlab' }); t.textContent = r.label; svg.appendChild(t);
      const dot = (v, col, rad, kind) => {
        const c = svgEl('circle', { cx: x(v), cy: y, r: rad, fill: col, stroke: css('--surface'), 'stroke-width': 2 });
        const hit = svgEl('circle', { cx: x(v), cy: y, r: rad + 5, fill: 'transparent' });
        hit.addEventListener('mousemove', ev => showTip(ev, `<b>${esc(r.label)}</b><br>${kind}: <b>${v.toFixed(1)}</b>` + (kind === 'Z32' && r.text ? `<br><span class="mono">${esc(r.text)}</span>` : '')));
        hit.addEventListener('mouseleave', hideTip);
        svg.appendChild(c); svg.appendChild(hit);
      };
      (r.nulls || []).forEach(v => dot(v, css('--null'), 4, opts.nullName || 'null'));
      (r.planted || []).forEach(v => dot(v, css('--series-3'), 4, opts.plantName || 'planted'));
      if (r.z32 != null) dot(r.z32, css('--series-1'), 6, 'Z32');
    });
    host.appendChild(svg);
  }

  function lineChart(host, series, opts) {
    host.innerHTML = '';
    const W = Math.max(640, host.clientWidth || 900), H = 330, L = 56, Rr = 120, T = 18, B = 40;
    const all = series.flatMap(s => s.pts.map(p => p[1])).concat([opts.ref]);
    let lo = Math.floor(Math.min(...all) / 20) * 20, hi = Math.ceil(Math.max(...all) / 20) * 20;
    const xs = series[0].pts.map(p => p[0]); const xmax = Math.max(...xs);
    const x = v => L + v / xmax * (W - L - Rr), y = v => T + (hi - v) / (hi - lo) * (H - T - B);
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': opts.aria });
    for (let t = lo; t <= hi; t += 20) {
      svg.appendChild(svgEl('line', { x1: L, x2: W - Rr, y1: y(t), y2: y(t), class: 'ax' }));
      const tx = svgEl('text', { x: L - 6, y: y(t) + 4, 'text-anchor': 'end' }); tx.textContent = t; svg.appendChild(tx);
    }
    xs.forEach(v => { const tx = svgEl('text', { x: x(v), y: H - 20, 'text-anchor': 'middle' }); tx.textContent = v; svg.appendChild(tx); });
    const xl = svgEl('text', { x: (L + W - Rr) / 2, y: H - 4, 'text-anchor': 'middle' }); xl.textContent = opts.xlabel; svg.appendChild(xl);
    svg.appendChild(svgEl('line', { x1: L, x2: W - Rr, y1: y(opts.ref), y2: y(opts.ref), stroke: css('--text-2'), 'stroke-width': 1.5 }));
    const rl = svgEl('text', { x: L + 6, y: y(opts.ref) - 6 }); rl.textContent = opts.refLabel; svg.appendChild(rl);
    const ends = series.filter(s => s.main).map(s => ({ s, y: y(s.pts[s.pts.length - 1][1]) + 4 })).sort((a, b) => a.y - b.y);
    for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 15) ends[i].y = ends[i - 1].y + 15;
    const endY = new Map(ends.map(e => [e.s.name, e.y]));
    series.slice().sort((a, b) => (a.main ? 1 : 0) - (b.main ? 1 : 0)).forEach(s => {
      const col = s.main ? css(s.color) : css('--null');
      const d = s.pts.map((p, i) => (i ? 'L' : 'M') + x(p[0]) + ',' + y(p[1])).join(' ');
      svg.appendChild(svgEl('path', { d, fill: 'none', stroke: col, 'stroke-width': s.main ? 2 : 1, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', opacity: s.main ? 1 : 0.8 }));
      if (s.main) {
        s.pts.forEach(p => {
          svg.appendChild(svgEl('circle', { cx: x(p[0]), cy: y(p[1]), r: 4, fill: col, stroke: css('--surface'), 'stroke-width': 2 }));
          const hit = svgEl('circle', { cx: x(p[0]), cy: y(p[1]), r: 9, fill: 'transparent' });
          hit.addEventListener('mousemove', ev => showTip(ev, `<b>${esc(s.name)}</b>, ${p[0]} glyph(s) freed<br>best score <b>${p[1].toFixed(1)}</b>` + (p[2] ? `<br><span class="mono">${esc(p[2])}</span>` : '')));
          hit.addEventListener('mouseleave', hideTip); svg.appendChild(hit);
        });
        const last = s.pts[s.pts.length - 1];
        const t = svgEl('text', { x: x(last[0]) + 10, y: endY.get(s.name), class: 'rowlab' }); t.textContent = s.name; svg.appendChild(t);
      }
    });
    host.appendChild(svg);
  }

  function drawCharts() {
    const ref = D.english.median;
    stripChart($('#chartHyp'), D.hypChart, { aria: 'Best Z32 score per hypothesis against shuffled-order nulls and planted solutions', ref, refLabel: 'real Zodiac text (median)', nullName: 'shuffled Z32', plantName: 'planted plaintext' });
    stripChart($('#chartSweep'), D.sweepChart, { aria: 'Best Z32 score per key sweep against null and planted maxima', ref, refLabel: 'real Zodiac text (median)', nullName: 'random-letter null', plantName: 'planted positive', labelW: 340 });
    lineChart($('#chartErr'), D.errSeries, { aria: 'Best score as more key letters are freed', ref, refLabel: 'English median', xlabel: 'glyphs whose key letter is allowed to change' });
  }

  loadKey('340');
  vSel.value = 2; drawViz();
  encode();
  drawCharts();
  addEventListener('resize', () => { clearTimeout(window.__rz); window.__rz = setTimeout(drawCharts, 150); });
})();
