// Page code: trend-chart renderer, static charts, visualizer controls and tools.
// Relies on core.js (LOTTO, parseHistory, backtest, findDraw, findRun) being loaded first.
(function () {
  var DATA = JSON.parse(document.getElementById('data').textContent);
  var HC = JSON.parse(document.getElementById('hist').textContent);
  var HIST = {pl5: parseHistory('pl5', HC.pl5), ssq: parseHistory('ssq', HC.ssq), dlt: parseHistory('dlt', HC.dlt)};
  var NS = 'http://www.w3.org/2000/svg';
  var P2 = function (n) { return (n < 10 ? '0' : '') + n; };
  var tip = document.getElementById('tip');
  var RULE_TEXT = {
    repeat: 'repeat the previous draw (重号)', hot: 'most frequent in the window (热号)',
    cold: 'longest absent, “overdue” (冷号)', neighbour: 'one above/below the previous draw (邻号)',
    trend: 'continue the last step (趋势)', sum_tail: 'last digit of previous sum (和尾)', random: 'random pick (control)'
  };
  var GAME_LABEL = {pl5: '排列5 digits', ssq_red: '双色球 red', ssq_blue: '双色球 blue', dlt_front: '大乐透 front', dlt_back: '大乐透 back'};

  function showTip(ev, h) {
    tip.innerHTML = h; tip.style.display = 'block';
    var w = tip.offsetWidth, hh = tip.offsetHeight;
    var x = Math.min(ev.clientX + 14, window.innerWidth - w - 8);
    var y = ev.clientY + 14 + hh > window.innerHeight - 8 ? ev.clientY - hh - 10 : ev.clientY + 14;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }
  function hideTip() { tip.style.display = 'none'; }
  function el(tag, attrs, parent) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function txt(parent, x, y, s, attrs) {
    var a = {x: x, y: y}; for (var k in attrs || {}) a[k] = attrs[k];
    var t = el('text', a, parent); t.textContent = s; return t;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function fmtDraw(tag, r) {
    if (tag === 'pl5') return r.m.join('');
    return r.m.map(P2).join(' ') + (r.x && r.x.length ? ' <span style="color:var(--muted)">+ ' + r.x.map(P2).join(' ') + '</span>' : '');
  }

  // ------------------------------------------------------------ trend chart
  var ZONES = {ssq: [[1, 11], [12, 22], [23, 33]], dlt: [[1, 7], [8, 14], [15, 21], [22, 28], [29, 35]]};

  function renderTrend(box, tag, rows, opt) {
    box.innerHTML = '';
    opt = opt || {};
    var ch = 20, headH = 24, labelW = 70, cw, N;
    if (tag === 'pl5') { cw = 12; N = 50; labelW = 62; } else { cw = 22; N = LOTTO[tag].N; }
    var leftW = tag === 'pl5' ? 5 * 15 + 26 : 0, x0 = labelW + leftW;
    var W = x0 + N * cw + 1, Hh = headH + rows.length * ch + 1;
    var svg = el('svg', {width: W, height: Hh, viewBox: '0 0 ' + W + ' ' + Hh, role: 'img', 'aria-label': 'Trend chart, one row per draw'}, box);
    svg.style.font = '11px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace';
    svg.style.maxWidth = '100%'; svg.style.height = 'auto';
    var zl = tag === 'pl5' ? [0, 1, 2, 3, 4].map(function (z) { return [z * 10 + 1, z * 10 + 10]; }) : ZONES[tag];
    zl.forEach(function (z, i) {
      el('rect', {x: x0 + (z[0] - 1) * cw, y: headH, width: (z[1] - z[0] + 1) * cw, height: rows.length * ch, fill: i % 2 ? 'var(--zoneB)' : 'var(--zoneA)'}, svg);
    });
    if (tag === 'pl5') el('rect', {x: labelW, y: headH, width: leftW, height: rows.length * ch, fill: 'var(--hdr)'}, svg);
    el('rect', {x: 0, y: 0, width: W, height: headH, fill: 'var(--soft)'}, svg);
    txt(svg, 6, 16, 'period', {fill: 'var(--muted)'});
    if (tag === 'pl5') {
      ['万', '千', '百', '十', '个'].forEach(function (c, i) { txt(svg, labelW + i * 15 + 7.5, 16, c, {'text-anchor': 'middle', fill: 'var(--muted)'}); });
      txt(svg, labelW + 75 + 13, 16, '和', {'text-anchor': 'middle', fill: 'var(--muted)'});
      for (var j = 0; j < N; j++) txt(svg, x0 + j * cw + cw / 2, 16, String(j % 10), {'text-anchor': 'middle', fill: 'var(--muted)', 'font-size': '10'});
    } else {
      for (var j = 1; j <= N; j++) txt(svg, x0 + (j - 1) * cw + cw / 2, 16, P2(j), {'text-anchor': 'middle', fill: 'var(--muted)', 'font-size': '10'});
    }
    var g = el('g', {stroke: 'var(--gridc)', 'stroke-width': 1, 'shape-rendering': 'crispEdges'}, svg);
    for (var j = 0; j <= N; j++) el('line', {x1: x0 + j * cw + 0.5, x2: x0 + j * cw + 0.5, y1: headH, y2: Hh}, g);
    if (tag === 'pl5') for (var j = 0; j <= 5; j++) el('line', {x1: labelW + j * 15 + 0.5, x2: labelW + j * 15 + 0.5, y1: headH, y2: Hh}, g);
    for (var i = 0; i <= rows.length; i++) el('line', {x1: 0, x2: W, y1: headH + i * ch + 0.5, y2: headH + i * ch + 0.5}, g);
    var hl = el('rect', {x: 0, y: 0, width: W, height: ch, fill: 'var(--s1)', 'fill-opacity': 0.1, display: 'none'}, svg);
    var linesG = el('g', {}, svg);
    var rad = Math.min(cw, ch) / 2 - 1;

    function mark(cx, cy, rep, nb) {
      if (opt.rep && rep) el('circle', {cx: cx, cy: cy, r: rad, fill: 'none', stroke: 'var(--s2)', 'stroke-width': 2}, svg);
      else if (opt.nb && nb) el('circle', {cx: cx, cy: cy, r: rad, fill: 'none', stroke: 'var(--s3)', 'stroke-width': 2, 'stroke-dasharray': '3 2'}, svg);
    }

    rows.forEach(function (r, i) {
      var y = headH + i * ch, cy = y + ch / 2 + 4, prev = i > 0 ? rows[i - 1] : null;
      if (r.next) el('rect', {x: 0, y: y + 1, width: W, height: ch - 1, fill: 'var(--good-soft)'}, svg);
      txt(svg, 6, cy, r.label, {fill: r.next ? 'var(--good)' : 'var(--muted)', 'font-weight': r.next ? '700' : '400'});
      if (tag === 'pl5') {
        r.m.forEach(function (d, q) {
          var dup = r.m.filter(function (v) { return v === d; }).length > 1;
          txt(svg, labelW + q * 15 + 7.5, cy, String(d), {'text-anchor': 'middle', fill: dup ? 'var(--rep)' : 'var(--s1)', 'font-weight': dup ? '700' : '400'});
          var cx = x0 + (q * 10 + d) * cw + cw / 2;
          mark(cx, y + ch / 2, prev && prev.m[q] === d, prev && Math.abs(prev.m[q] - d) === 1);
          txt(svg, cx, cy, String(d), {'text-anchor': 'middle', fill: 'var(--ink)'});
        });
        txt(svg, labelW + 75 + 13, cy, String(r.m.reduce(function (a, b) { return a + b; }, 0)), {'text-anchor': 'middle', fill: 'var(--ink)'});
      } else {
        r.m.forEach(function (n) {
          var cx = x0 + (n - 1) * cw + cw / 2;
          var rep = prev && prev.m.indexOf(n) >= 0;
          var nb = prev && !rep && (prev.m.indexOf(n - 1) >= 0 || prev.m.indexOf(n + 1) >= 0);
          mark(cx, y + ch / 2, rep, nb);
          txt(svg, cx, cy, P2(n), {'text-anchor': 'middle', fill: 'var(--ink)'});
        });
      }
      var hit = el('rect', {x: 0, y: y, width: W, height: ch, fill: 'transparent'}, svg);
      hit.addEventListener('mousemove', function (ev) {
        hl.setAttribute('y', y); hl.setAttribute('display', 'inline');
        showTip(ev, '<b>' + esc(r.p || r.label) + '</b>' + (r.d ? ' · ' + r.d : '') + '<br><span class="mono">' + fmtDraw(tag, r) + '</span>' +
          (r.next ? '<br><i>the next draw, not in the picture</i>' : '') + (r.note ? '<br>' + r.note : ''));
      });
      hit.addEventListener('mouseleave', function () { hl.setAttribute('display', 'none'); hideTip(); });
    });
    if (tag === 'pl5' && opt.lines) {
      for (var q = 0; q < 5; q++) {
        var pts = rows.map(function (r, i) { return (x0 + (q * 10 + r.m[q]) * cw + cw / 2) + ',' + (headH + i * ch + ch / 2); }).join(' ');
        el('polyline', {points: pts, fill: 'none', stroke: 'var(--s1)', 'stroke-width': 1.5, 'stroke-opacity': 0.45, 'stroke-linejoin': 'round'}, linesG);
      }
    }
    return svg;
  }

  // ------------------------------------------------------------ visualizer
  var IMG = {pl5: 'img/chart1-pai-lie-5.png', ssq: 'img/chart2-shuangseqiu-red.png', dlt: 'img/chart3-daletou-front.png'};
  var vzTag = 'pl5';
  function chartRows(tag, withNext) {
    var rows = DATA.table[tag].map(function (r) {
      return {label: r.period, p: r.period, d: r.date, m: r.chart, x: r.extra || [],
              note: (tag === 'pl5' ? r.chart.join('') === r.official.join('') : r.chart.join() === r.official.slice().sort(function (a, b) { return a - b; }).join()) ? 'matches the official result ✓' : 'differs from the official result'};
    });
    if (withNext) {
      var n = DATA.verification[tag].next;
      rows.push({label: n.period, p: n.period, d: n.date, m: tag === 'pl5' ? n.digits : n.main.slice().sort(function (a, b) { return a - b; }), x: n.extra || [], next: true});
    }
    return rows;
  }
  function legendItem(svgInner, label) { return '<span><svg width="18" height="18" aria-hidden="true">' + svgInner + '</svg>' + label + '</span>'; }
  function drawViz() {
    var opt = {rep: document.getElementById('vz-rep').checked, nb: document.getElementById('vz-nb').checked,
               lines: document.getElementById('vz-lines').checked};
    var withNext = document.getElementById('vz-next').checked;
    renderTrend(document.getElementById('vz-chart'), vzTag, chartRows(vzTag, withNext), opt);
    document.getElementById('vz-img').src = IMG[vzTag];
    document.getElementById('vz-orig-box').style.display = document.getElementById('vz-orig').checked ? '' : 'none';
    var L = [];
    if (vzTag === 'pl5') {
      L.push('<span><b style="color:var(--rep)">9</b>&nbsp;digit doubled within its draw (red in the app)</span>');
      if (opt.lines) L.push(legendItem('<line x1="1" y1="9" x2="17" y2="9" stroke="var(--s1)" stroke-opacity=".6" stroke-width="2"/>', 'path of each position, draw to draw'));
    }
    if (opt.rep) L.push(legendItem('<circle cx="9" cy="9" r="7" fill="none" stroke="var(--s2)" stroke-width="2"/>', vzTag === 'pl5' ? 'same digit as the previous draw, same position' : 'also drawn in the previous draw'));
    if (opt.nb) L.push(legendItem('<circle cx="9" cy="9" r="7" fill="none" stroke="var(--s3)" stroke-width="2" stroke-dasharray="3 2"/>', 'one above or below a previous number'));
    if (withNext) L.push(legendItem('<rect x="1" y="4" width="16" height="10" fill="var(--good-soft)" stroke="var(--good)"/>', 'the next draw (5–6 Oct 2021)'));
    document.getElementById('vz-legend').innerHTML = L.join('');
  }
  Array.prototype.forEach.call(document.querySelectorAll('#vz-tabs button'), function (b) {
    b.addEventListener('click', function () {
      Array.prototype.forEach.call(document.querySelectorAll('#vz-tabs button'), function (x) { x.classList.toggle('on', x === b); });
      vzTag = b.getAttribute('data-t');
      document.getElementById('vz-lines').parentNode.style.display = vzTag === 'pl5' ? '' : 'none';
      drawViz();
    });
  });
  ['vz-rep', 'vz-nb', 'vz-lines', 'vz-next', 'vz-orig'].forEach(function (id) { document.getElementById(id).addEventListener('change', drawViz); });
  drawViz();

  // ------------------------------------------------------------ frequency bars
  function barChart(box, counts, labels, expected, unit) {
    var W = 340, Hh = 170, m = {l: 30, r: 8, t: 10, b: 24};
    var n = counts.length, iw = W - m.l - m.r, ih = Hh - m.t - m.b;
    var ymax = Math.max(Math.ceil(Math.max.apply(null, counts.concat([expected])) / 5) * 5, 5);
    var svg = el('svg', {viewBox: '0 0 ' + W + ' ' + Hh, role: 'img', 'aria-label': 'bar chart of counts per number'}, box);
    svg.style.font = '10px -apple-system,system-ui,sans-serif';
    var step = ymax <= 10 ? 2 : 5;
    for (var v = 0; v <= ymax; v += step) {
      var y = m.t + ih - v / ymax * ih;
      el('line', {x1: m.l, x2: W - m.r, y1: y, y2: y, stroke: 'var(--grid)'}, svg);
      txt(svg, m.l - 4, y + 3, String(v), {'text-anchor': 'end', fill: 'var(--ink2)'});
    }
    var bw = iw / n;
    counts.forEach(function (c, i) {
      var x = m.l + i * bw + 1, w = Math.max(bw - 2, 1), h = c / ymax * ih, y = m.t + ih - h, r = Math.min(4, w / 2, h);
      if (h > 0) el('path', {d: 'M' + x + ',' + (m.t + ih) + ' V' + (y + r) + ' Q' + x + ',' + y + ' ' + (x + r) + ',' + y + ' H' + (x + w - r) + ' Q' + (x + w) + ',' + y + ' ' + (x + w) + ',' + (y + r) + ' V' + (m.t + ih) + ' Z', fill: 'var(--s1)'}, svg);
      if (n <= 10 || i === 0 || (i + 1) % 5 === 0) txt(svg, m.l + i * bw + bw / 2, Hh - 8, labels[i], {'text-anchor': 'middle', fill: 'var(--ink2)'});
    });
    var ey = m.t + ih - expected / ymax * ih;
    el('line', {x1: m.l, x2: W - m.r, y1: ey, y2: ey, stroke: 'var(--ink2)', 'stroke-dasharray': '4 3', 'stroke-width': 1.5}, svg);
    el('line', {x1: m.l, x2: W - m.r, y1: m.t + ih, y2: m.t + ih, stroke: 'var(--axis)'}, svg);
    counts.forEach(function (c, i) {
      var hit = el('rect', {x: m.l + i * bw, y: m.t, width: bw, height: ih, fill: 'transparent'}, svg);
      hit.addEventListener('mousemove', function (ev) { showTip(ev, '<b>' + labels[i] + '</b>: ' + c + ' ' + unit + '<br>expected ' + expected.toFixed(1)); });
      hit.addEventListener('mouseleave', hideTip);
    });
  }
  var fq = {pl5: DATA.windows.pl5.digit_counts, ssq: DATA.windows.ssq.counts, dlt: DATA.windows.dlt.counts};
  barChart(document.getElementById('fq-pl5'), fq.pl5, fq.pl5.map(function (_, i) { return String(i); }), 25, 'times');
  barChart(document.getElementById('fq-ssq'), fq.ssq, fq.ssq.map(function (_, i) { return P2(i + 1); }), 300 / 33, 'times');
  barChart(document.getElementById('fq-dlt'), fq.dlt, fq.dlt.map(function (_, i) { return P2(i + 1); }), 250 / 35, 'times');
  (function () {
    var h = '<table class="t compact"><tr><th>Number</th><th>排列5 (digit, of 250)</th><th>双色球 red (of 300)</th><th>大乐透 front (of 250)</th></tr>';
    for (var i = 0; i <= 35; i++) {
      h += '<tr><td class="mono">' + (i < 10 ? i + (i ? ' / ' + P2(i) : '') : P2(i)) + '</td><td class="num">' + (i < 10 ? fq.pl5[i] : '') +
        '</td><td class="num">' + (i >= 1 && i <= 33 ? fq.ssq[i - 1] : '') + '</td><td class="num">' + (i >= 1 ? fq.dlt[i - 1] : '') + '</td></tr>';
    }
    document.getElementById('fq-table').innerHTML = h + '</table>';
  })();

  // ------------------------------------------------------------ z dot plot
  (function () {
    var games = ['pl5', 'ssq_red', 'ssq_blue', 'dlt_front', 'dlt_back'], rows = [];
    games.forEach(function (gm) { Object.keys(DATA.backtest.backtest[gm].rules).forEach(function (r) { rows.push([gm, r]); }); });
    var W = 720, rh = 19, m = {l: 230, r: 20, t: 8, b: 34}, Hh = m.t + rows.length * rh + m.b;
    var zs = []; rows.forEach(function (x) { zs.push(Math.abs(DATA.backtest.backtest[x[0]].rules[x[1]].z), Math.abs(DATA.backtest.backtest_2014[x[0]].rules[x[1]].z)); });
    var zr = Math.max(4, Math.ceil(Math.max.apply(null, zs)));
    var X = function (z) { return m.l + (z + zr) / (2 * zr) * (W - m.l - m.r); };
    var svg = el('svg', {viewBox: '0 0 ' + W + ' ' + Hh, role: 'img', 'aria-label': 'z-scores of each rule against chance'}, document.getElementById('zplot'));
    svg.style.font = '11.5px -apple-system,system-ui,sans-serif';
    var bot = m.t + rows.length * rh;
    el('rect', {x: X(-2), y: m.t, width: X(2) - X(-2), height: rows.length * rh, fill: 'var(--soft)'}, svg);
    for (var z = -zr; z <= zr; z++) {
      el('line', {x1: X(z), x2: X(z), y1: m.t, y2: bot, stroke: z === 0 ? 'var(--axis)' : 'var(--grid)', 'stroke-width': z === 0 ? 1.5 : 1}, svg);
      txt(svg, X(z), bot + 14, (z > 0 ? '+' : '') + z, {'text-anchor': 'middle', fill: 'var(--ink2)'});
    }
    txt(svg, (X(-zr) + X(zr)) / 2, bot + 29, 'z = (result − chance) ÷ standard error', {'text-anchor': 'middle', fill: 'var(--ink2)'});
    var last = null;
    rows.forEach(function (x, i) {
      var gm = x[0], r = x[1], y = m.t + i * rh + rh / 2;
      if (gm !== last && i > 0) el('line', {x1: 0, x2: W - m.r, y1: m.t + i * rh, y2: m.t + i * rh, stroke: 'var(--line)'}, svg);
      txt(svg, 4, y + 4, gm !== last ? GAME_LABEL[gm] : '', {fill: 'var(--ink)', 'font-weight': '600'});
      txt(svg, m.l - 8, y + 4, r.replace('_', ' '), {'text-anchor': 'end', fill: 'var(--ink2)'});
      last = gm;
      var a = DATA.backtest.backtest[gm], b = DATA.backtest.backtest_2014[gm];
      var za = a.rules[r].z, zb = b.rules[r].z;
      el('circle', {cx: X(za), cy: y, r: 5, fill: 'var(--s1)', stroke: 'var(--panel)', 'stroke-width': 2}, svg);
      var dx = X(zb);
      el('path', {d: 'M' + dx + ' ' + (y - 6) + ' L' + (dx + 6) + ' ' + y + ' L' + dx + ' ' + (y + 6) + ' L' + (dx - 6) + ' ' + y + 'Z', fill: 'var(--s2)', stroke: 'var(--panel)', 'stroke-width': 2}, svg);
      var fmt = function (bb, v) { return gm === 'pl5' ? (v * 100).toFixed(2) + '% digits right' : v.toFixed(3) + ' right per draw'; };
      var hit = el('rect', {x: 0, y: m.t + i * rh, width: W, height: rh, fill: 'transparent'}, svg);
      hit.addEventListener('mousemove', function (ev) {
        showTip(ev, '<b>' + GAME_LABEL[gm] + ' · ' + RULE_TEXT[r] + '</b><br>chance: ' + (gm === 'pl5' ? '10%' : a.chance.toFixed(3)) +
          '<br>all ' + a.draws + ' draws: ' + fmt(a, a.rules[r].v) + ', z ' + (za >= 0 ? '+' : '') + za.toFixed(2) +
          '<br>since 2014 (' + b.draws + '): ' + fmt(b, b.rules[r].v) + ', z ' + (zb >= 0 ? '+' : '') + zb.toFixed(2));
      });
      hit.addEventListener('mouseleave', hideTip);
    });
  })();

  // ------------------------------------------------------------ 大乐透 by year
  (function () {
    var ys = DATA.dlt_years, W = 720, Hh = 230, m = {l: 44, r: 70, t: 12, b: 28};
    var lo = 0.10, hi = 0.35, iw = W - m.l - m.r, ih = Hh - m.t - m.b;
    var X = function (i) { return m.l + i / (ys.length - 1) * iw; }, Y = function (v) { return m.t + ih - (v - lo) / (hi - lo) * ih; };
    var svg = el('svg', {viewBox: '0 0 ' + W + ' ' + Hh, role: 'img', 'aria-label': 'line chart, share of front balls 29–35 by year'}, document.getElementById('yrplot'));
    svg.style.font = '11px -apple-system,system-ui,sans-serif';
    for (var v = 0.10; v <= 0.3501; v += 0.05) {
      el('line', {x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), stroke: 'var(--grid)'}, svg);
      txt(svg, m.l - 6, Y(v) + 4, Math.round(v * 100) + '%', {'text-anchor': 'end', fill: 'var(--ink2)'});
    }
    ys.forEach(function (y, i) { if (i % 2 === 0 || i === ys.length - 1) txt(svg, X(i), Hh - 8, y.year, {'text-anchor': 'middle', fill: 'var(--ink2)'}); });
    el('line', {x1: m.l, x2: W - m.r, y1: Y(0.2), y2: Y(0.2), stroke: 'var(--ink2)', 'stroke-dasharray': '4 3', 'stroke-width': 1.5}, svg);
    txt(svg, W - m.r + 6, Y(0.2) + 4, 'chance 20%', {fill: 'var(--ink2)'});
    el('path', {d: ys.map(function (y, i) { return (i ? 'L' : 'M') + X(i) + ' ' + Y(y.share_29_35); }).join(' '), fill: 'none', stroke: 'var(--s1)', 'stroke-width': 2, 'stroke-linejoin': 'round'}, svg);
    ys.forEach(function (y, i) { el('circle', {cx: X(i), cy: Y(y.share_29_35), r: 4, fill: 'var(--s1)', stroke: 'var(--panel)', 'stroke-width': 2}, svg); });
    var cross = el('line', {x1: 0, x2: 0, y1: m.t, y2: m.t + ih, stroke: 'var(--axis)', display: 'none'}, svg);
    var ov = el('rect', {x: m.l - 10, y: m.t, width: iw + 20, height: ih, fill: 'transparent'}, svg);
    ov.addEventListener('mousemove', function (ev) {
      var r = svg.getBoundingClientRect(), sx = (ev.clientX - r.left) * W / r.width;
      var i = Math.max(0, Math.min(ys.length - 1, Math.round((sx - m.l) / iw * (ys.length - 1)))), y = ys[i];
      cross.setAttribute('x1', X(i)); cross.setAttribute('x2', X(i)); cross.setAttribute('display', 'inline');
      showTip(ev, '<b>' + y.year + '</b> · ' + y.draws + ' draws<br>balls 29–35: ' + (y.share_29_35 * 100).toFixed(1) + '% (chance 20%)<br>flatness test p = ' + (y.p < 0.001 ? y.p.toExponential(1) : y.p.toFixed(3)));
    });
    ov.addEventListener('mouseleave', function () { cross.setAttribute('display', 'none'); hideTip(); });
  })();

  // ------------------------------------------------------------ tools: parsing
  function parseLine(raw, tag) {
    var label = null, s = raw;
    var lm = s.match(/^\s*(\d{7})\s*:\s*(.*)$/);
    if (lm) { label = lm[1]; s = lm[2]; }
    if (/^\s*\d{5}\s*$/.test(s) && (!tag || tag === 'pl5')) return {label: label, tag: 'pl5', m: s.trim().split('').map(Number), x: []};
    var nums = (s.match(/\d+/g) || []).map(Number);
    var t = tag;
    if (!t) {
      if (nums.length === 5 && nums.every(function (v) { return v <= 9; }) && (nums.indexOf(0) >= 0 || new Set(nums).size < 5)) t = 'pl5';
      else if (nums.length === 6 || (nums.length === 7 && nums.slice(0, 6).every(function (v) { return v >= 1 && v <= 33; }) && nums[6] >= 1 && nums[6] <= 16)) t = 'ssq';
      else if (nums.length === 5 || nums.length === 7) t = 'dlt';
      else return {error: 'could not tell which lottery: ' + raw};
    }
    var L = LOTTO[t];
    if (nums.length < L.K) return {error: 'need ' + L.K + ' numbers for ' + L.name + ': ' + raw};
    var m = nums.slice(0, L.K), x = t === 'pl5' ? [] : nums.slice(L.K, L.K + L.xK);
    var maxv = t === 'pl5' ? 9 : L.N, minv = t === 'pl5' ? 0 : 1;
    if (m.some(function (v) { return v < minv || v > maxv; })) return {error: 'numbers out of range for ' + L.name + ': ' + raw};
    if (t !== 'pl5' && new Set(m).size < m.length) return {error: 'repeated ball in ' + L.name + ' line: ' + raw};
    if (t !== 'pl5') m.sort(function (a, b) { return a - b; });
    return {label: label, tag: t, m: m, x: x};
  }

  // ------------------------------------------------------------ draw finder
  function hiDraw(tag, h, want) {
    if (tag === 'pl5') return h.m.map(function (d, q) { return d === want[q] ? '<b class="hit">' + d + '</b>' : d; }).join('');
    return h.m.map(function (n) { return want.indexOf(n) >= 0 ? '<b class="hit">' + P2(n) + '</b>' : P2(n); }).join(' ') +
      (h.x.length ? ' <span class="muted">+ ' + h.x.map(P2).join(' ') + '</span>' : '');
  }
  function runFinder() {
    var sel = document.getElementById('df-game').value, tag = sel === 'auto' ? null : sel;
    var lines = document.getElementById('df-in').value.split('\n').filter(function (l) { return l.trim(); });
    var out = document.getElementById('df-out');
    if (!lines.length) { out.innerHTML = ''; return; }
    var parsed = [];
    for (var i = 0; i < lines.length; i++) {
      var p = parseLine(lines[i], tag || (parsed[0] && parsed[0].tag));
      if (p.error) { out.innerHTML = '<p style="color:var(--warn)">' + esc(p.error) + '</p>'; return; }
      parsed.push(p);
    }
    var t = parsed[0].tag, H = HIST[t], K = LOTTO[t].K;
    if (parsed.length === 1) {
      var want = parsed[0].m, res = findDraw(HIST, t, want).slice(0, 6);
      var h = '<p>' + LOTTO[t].name + ', closest of ' + H.length.toLocaleString() + ' official draws (' + H[0].p + '–' + H[H.length - 1].p + '):</p>' +
        '<table class="t compact"><tr><th>Period</th><th>Date</th><th>Official result (<b class="hit">bold</b> = in your line)</th><th>Right</th></tr>';
      res.forEach(function (x) { var d = H[x[1]]; h += '<tr><td class="mono">' + d.p + '</td><td class="mono">' + d.d + '</td><td class="mono">' + hiDraw(t, d, want) + '</td><td class="num">' + x[0] + ' of ' + K + '</td></tr>'; });
      out.innerHTML = h + '</table>';
      return;
    }
    var run = findRun(HIST, t, parsed.map(function (p) { return p.m; }));
    var a = H[run.start], b = H[run.start + parsed.length - 1];
    var h = '<p><b>' + LOTTO[t].name + '</b>: best consecutive run is periods <b class="mono">' + a.p + '–' + b.p + '</b> (' + a.d + ' to ' + b.d + '), with <b>' + run.matches + ' of ' + parsed.length + '</b> lines identical to the official draws.</p>' +
      '<table class="t compact"><tr><th>Your line</th><th>Period</th><th>Official</th><th></th></tr>';
    parsed.forEach(function (p, i) {
      var d = H[run.start + i], same = t === 'pl5' ? d.m.join() === p.m.join() : d.m.slice().sort(function (x, y) { return x - y; }).join() === p.m.join();
      h += '<tr><td class="mono">' + (t === 'pl5' ? p.m.join('') : p.m.map(P2).join(' ')) + '</td><td class="mono">' + d.p + '</td><td class="mono">' + hiDraw(t, d, p.m) + '</td><td class="' + (same ? 'ok' : '') + '">' + (same ? '✓' : '✗') + '</td></tr>';
    });
    out.innerHTML = h + '</table>';
  }
  document.getElementById('df-go').addEventListener('click', runFinder);
  document.getElementById('df-demo').addEventListener('click', function () {
    document.getElementById('df-in').value = DATA.table.dlt.slice(0, 10).map(function (r) { return r.chart.map(P2).join(' '); }).join('\n');
    document.getElementById('df-game').value = 'auto';
    runFinder();
  });
  runFinder();

  // ------------------------------------------------------------ encoder
  function encDefault(tag) {
    var H = HIST[tag], s = DATA.verification[tag].start + 50;
    return H.slice(s, s + 10).map(function (h) {
      return h.p + ': ' + (tag === 'pl5' ? h.m.join('') : h.m.map(P2).join(' ') + ' + ' + h.x.map(P2).join(' '));
    }).join('\n');
  }
  function runEncoder() {
    var tag = document.getElementById('en-game').value;
    var lines = document.getElementById('en-in').value.split('\n').filter(function (l) { return l.trim(); });
    var rows = [], out = document.getElementById('en-out');
    for (var i = 0; i < lines.length; i++) {
      var p = parseLine(lines[i], tag);
      if (p.error) { out.innerHTML = '<p style="color:var(--warn);padding:8px">' + esc(p.error) + '</p>'; return; }
      var lab = p.label || ('#' + (i + 1)), d = null;
      if (p.label) { var hh = HIST[tag].filter(function (h) { return h.p === p.label; })[0]; if (hh) d = hh.d; }
      rows.push({label: lab, p: lab, d: d, m: p.m, x: p.x});
    }
    if (!rows.length) { out.innerHTML = ''; return; }
    renderTrend(out, tag, rows, {lines: true});
  }
  document.getElementById('en-game').addEventListener('change', function () {
    document.getElementById('en-in').value = encDefault(this.value); runEncoder();
  });
  document.getElementById('en-go').addEventListener('click', runEncoder);
  document.getElementById('en-in').value = encDefault('pl5');
  runEncoder();

  // ------------------------------------------------------------ backtester
  var RULES = {pl5: ['hot', 'cold', 'repeat', 'neighbour', 'trend', 'sum_tail'], ball: ['hot', 'cold', 'repeat', 'neighbour', 'random']};
  function fillRules() {
    var g = document.getElementById('bt-game').value, sel = document.getElementById('bt-rule');
    sel.innerHTML = (g === 'pl5' ? RULES.pl5 : RULES.ball).map(function (r) { return '<option value="' + r + '">' + RULE_TEXT[r] + '</option>'; }).join('');
  }
  function runBacktest() {
    var g = document.getElementById('bt-game').value, r = document.getElementById('bt-rule').value;
    var W = Math.max(5, Math.min(500, parseInt(document.getElementById('bt-w').value, 10) || 50));
    var since = document.getElementById('bt-since').value;
    var res = backtest(HIST, g, r, W, since), out = document.getElementById('bt-out');
    if (!res || !res.draws) { out.innerHTML = '<p>No draws to score.</p>'; return; }
    var within = Math.abs(res.z) < 2;
    var h = '<div class="kv"><span class="muted">draws scored</span><span>' + res.draws.toLocaleString() + '</span>' +
      '<span class="muted">average right per draw</span><span><b>' + res.mean.toFixed(3) + '</b> (chance ' + res.chance.toFixed(3) + ')</span>' +
      '<span class="muted">z</span><span><b>' + (res.z >= 0 ? '+' : '') + res.z.toFixed(2) + '</b> ' +
      (within ? '— within what luck produces' : '— beyond ±2: try “since 2014”, or remember how many rules have been tried') + '</span>' +
      (g === 'pl5' ? '<span class="muted">all 5 digits right</span><span>' + res.exact + ' times (chance ' + (res.draws * 1e-5).toFixed(2) + ')</span>' : '') + '</div>';
    h += '<table class="t compact" style="margin-top:8px;max-width:420px"><tr><th>Right in a draw</th><th>Observed</th><th>Expected by chance</th></tr>';
    res.dist.forEach(function (c, j) { h += '<tr><td class="num">' + j + '</td><td class="num">' + c + '</td><td class="num">' + res.expected[j].toFixed(1) + '</td></tr>'; });
    out.innerHTML = h + '</table>';
  }
  document.getElementById('bt-game').addEventListener('change', fillRules);
  document.getElementById('bt-go').addEventListener('click', runBacktest);
  fillRules();
  runBacktest();
})();
