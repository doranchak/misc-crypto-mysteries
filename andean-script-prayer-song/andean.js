// Old Andean Script encoder: English letters -> positional letter forms -> SVG.
// Letter forms come from window.GLYPHS (glyphs.js), traced from the creator's
// April-2023 alphabet chart. Rules for choosing forms follow the chart's notes.
(function () {
  'use strict';
  const VOW = new Set(['A', 'E', 'I', 'O', 'U']);
  const isV = c => VOW.has(c);
  const NS = 'http://www.w3.org/2000/svg';

  // ---- 1. which form of each letter --------------------------------------
  // returns [{ch, glyph, form, rule}] for one word (letters A-Z only)
  function forms(word) {
    const L = word.toUpperCase().replace(/[^A-Z]/g, '').split('');
    const n = L.length, out = [];
    if (!n) return out;
    if (n === 1) return [{ ch: L[0], glyph: L[0] + '_isolated', form: 'isolated', rule: 'one-letter word' }];
    for (let i = 0; i < n; i++) {
      const c = L[i], prev = L[i - 1], next = L[i + 1];
      if (i === 0) { out.push({ ch: c, glyph: c + '_initial', form: 'initial', rule: 'first letter' }); continue; }
      if (i === n - 1) { out.push({ ch: c, glyph: c + '_final', form: 'final', rule: 'last letter' }); continue; }
      let v = 0, rule = 'medial';
      const seen = L.slice(0, i).includes(c);
      switch (c) {
        case 'A':
          if (isV(next)) { v = 2; rule = 'medial A 2: before a vowel'; }
          else if (isV(prev)) { v = 3; rule = 'medial A 3: after a vowel'; }
          else v = 1; break;
        case 'E':
          if (isV(prev)) { v = 2; rule = 'medial E 2: after a vowel'; } else v = 1; break;
        case 'O':
          if (isV(next)) { v = 2; rule = 'medial O 2: before a vowel'; }
          else if (isV(prev) || prev === 'K') { v = 3; rule = 'medial O 3: after a vowel or K'; }
          else v = 1; break;
        case 'H':
          if (isV(next)) { v = 3; rule = 'medial H 3: before a vowel'; }
          else if (seen) { v = 2; rule = 'medial H 2: an H came earlier in the word'; }
          else v = 1; break;
        case 'B': case 'P': case 'Q': case 'R':
          if (seen) { v = 2; rule = 'medial ' + c + ' 2: a ' + c + ' came earlier in the word'; } else v = 1; break;
      }
      const g = v ? c + '_medial' + v : c + '_medial';
      out.push({ ch: c, glyph: g, form: v ? 'medial ' + v : 'medial', rule });
    }
    // letters with a single medial form are stored without a number
    out.forEach(o => { if (!window.GLYPHS[o.glyph] && window.GLYPHS[o.ch + '_medial']) { o.glyph = o.ch + '_medial'; o.form = 'medial'; } });
    return out;
  }

  // ---- 2. lay one word out along a vertical bar ----------------------------
  // word coordinates: bar at x=0, reading downward from y=0 (600-dpi units)
  const OVERLAP = 0.12;   // fraction of each glyph's bar span shared with the next letter
  function layoutWord(word) {
    const fs = forms(word);
    const place = [];
    let cursor = 0, barTop = null, barEnd = 0;
    fs.forEach((f, i) => {
      const g = window.GLYPHS[f.glyph];
      if (!g) return;
      const span = Math.max(40, g.bot - g.top);
      const gy = (i === 0 ? 0 : cursor - g.top);
      const gx = -g.bar;
      place.push(Object.assign({}, f, { g, x: gx, y: gy }));
      if (barTop === null) barTop = gy + g.top;
      barEnd = gy + g.top + (i === fs.length - 1 ? Math.min(span, 30) : span);
      cursor = gy + g.bot - span * OVERLAP;
    });
    let minX = 0, maxX = 0, maxY = 0, minY = 0;
    place.forEach(p => { minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x + p.g.w); maxY = Math.max(maxY, p.y + p.g.h); minY = Math.min(minY, p.y); });
    return { word, place, barTop: barTop || 0, barEnd, minX, maxX, minY, maxY, height: maxY - minY };
  }

  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  // draw a laid-out word into an SVG group (word coordinates)
  function drawWord(g, lay, opt) {
    opt = opt || {};
    const ink = opt.ink || 'currentColor';
    if (lay.place.length > 1) {
      el('line', { x1: 0, x2: 0, y1: lay.barTop, y2: lay.barEnd, stroke: ink, 'stroke-width': 9, 'stroke-linecap': 'round' }, g);
    }
    lay.place.forEach((p, i) => {
      const path = el('path', { d: p.g.d, transform: `translate(${p.x} ${p.y})`, fill: ink, 'fill-rule': 'evenodd', class: 'gl-letter' }, g);
      path.dataset.ch = p.ch; path.dataset.form = p.form; path.dataset.rule = p.rule; path.dataset.word = lay.word; path.dataset.i = i;
    });
    if (opt.stop) el('circle', { cx: 0, cy: lay.maxY + 22, r: 9, fill: ink }, g);
    return g;
  }

  // split "WE PRAY." into [{w:'WE', stop:false}, {w:'PRAY', stop:true}]
  function tokens(text) {
    return (text || '').split(/\s+/).filter(Boolean).map(t => ({ w: t.replace(/[^A-Za-z]/g, ''), stop: /[.!?]$/.test(t) })).filter(t => t.w);
  }

  // a stack of words read top -> bottom (one scripture column or one spoke)
  const WORD_GAP = 50, STOP_GAP = 60;
  function stackLayout(text) {
    const items = [];
    let y = 0, minX = 0, maxX = 0;
    tokens(text).forEach(t => {
      const lay = layoutWord(t.w);
      items.push({ lay, y: y - lay.minY, stop: t.stop });
      y += lay.height + (t.stop ? STOP_GAP : 0) + WORD_GAP;
      minX = Math.min(minX, lay.minX); maxX = Math.max(maxX, lay.maxX);
    });
    return { items, length: Math.max(0, y - WORD_GAP), minX, maxX };
  }
  function drawStack(g, st, opt) {
    st.items.forEach(it => {
      const sub = el('g', { transform: `translate(0 ${it.y})` }, g);
      drawWord(sub, it.lay, Object.assign({}, opt, { stop: it.stop }));
    });
  }

  // ---- 3. page layouts ------------------------------------------------------
  // Scripture: each line of text is one column, words top to bottom, columns left to right.
  function renderScripture(svg, text, opt) {
    svg.innerHTML = '';
    const lines = text.split(/\n/).map(s => s.trim()).filter(Boolean);
    let x = 0, maxLen = 0;
    const cols = lines.map(line => {
      const st = stackLayout(line);
      const cx = x - st.minX;
      x += (st.maxX - st.minX) + 60;
      maxLen = Math.max(maxLen, st.length);
      return { st, cx };
    });
    const root = el('g', { transform: 'translate(40 40)' }, svg);
    cols.forEach(c => { drawStack(el('g', { transform: `translate(${c.cx} 0)` }, root), c.st, opt); });
    svg.setAttribute('viewBox', `0 0 ${Math.max(200, x + 40)} ${maxLen + 160}`);
  }

  // Prayer song: one stack per spoke, spokes clockwise from the top, each rotated so
  // that its first word sits at the OUTER end and it reads in toward the circle.
  // Optional title columns stand to the left and right of the circle.
  function renderPrayer(svg, spokes, left, right, opt) {
    svg.innerHTML = '';
    const n = spokes.length;
    const R = 300, rIn = R + 40;                 // circle radius, inner end of spokes
    const stacks = spokes.map(s => stackLayout(s));
    const maxL = Math.max(200, ...stacks.map(s => s.length));
    const reach = rIn + maxL + 80;
    const cx = 0, cy = 0;
    const g = el('g', {}, svg);
    // the circle (decorative, like the original)
    el('circle', { cx, cy, r: R, fill: 'none', stroke: 'currentColor', 'stroke-width': 8 }, g);
    el('path', { d: `M ${-R * 0.62} ${R * 0.5} A ${R * 0.8} ${R * 0.8} 0 0 1 ${R * 0.35} ${-R * 0.72}`, fill: 'none', stroke: 'currentColor', 'stroke-width': 5 }, g);
    stacks.forEach((st, k) => {
      if (!st.items.length) return;
      const ang = 360 * k / n;
      const sg = el('g', { transform: `rotate(${ang} ${cx} ${cy}) translate(${cx} ${cy - rIn - st.length})` }, g);
      drawStack(sg, st, opt);
    });
    let minX = -reach, maxX = reach;
    const side = (text, sign) => {
      const st = stackLayout(text);
      if (!st.items.length) return;
      const x = sign * (reach + 60) - (sign < 0 ? st.maxX : st.minX);
      drawStack(el('g', { transform: `translate(${x} ${-st.length / 2})` }, g), st, opt);
      if (sign < 0) minX = Math.min(minX, x + st.minX - 40); else maxX = Math.max(maxX, x + st.maxX + 40);
    };
    side(left, -1); side(right, +1);
    svg.setAttribute('viewBox', `${minX} ${-reach} ${maxX - minX} ${2 * reach}`);
  }

  // a single glyph as an <svg> element (for tables and palettes)
  function glyphSVG(name, h) {
    const gd = window.GLYPHS[name];
    const s = document.createElementNS(NS, 'svg');
    if (!gd) return s;
    const scale = h / 300;
    s.setAttribute('viewBox', `0 0 ${gd.w} ${gd.h}`);
    s.setAttribute('width', Math.round(gd.w * scale));
    s.setAttribute('height', Math.round(gd.h * scale));
    el('path', { d: gd.d, fill: 'currentColor', 'fill-rule': 'evenodd' }, s);
    return s;
  }

  window.Andean = { forms, layoutWord, tokens, renderScripture, renderPrayer, glyphSVG, isV };
})();
