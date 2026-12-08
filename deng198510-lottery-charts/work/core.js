// Core logic shared by the report page and the node self-test (no DOM here).
// History rows: {p: period "2021063", d: "2021-06-08", m: [main numbers], x: [extra numbers]}
// For 排列5 the five digits are in m and x is empty.

var LOTTO = {
  pl5: {name: '排列5 Pick 5', N: 10, K: 5, digits: true},
  ssq: {name: '双色球 Double Color Ball', N: 33, K: 6, xN: 16, xK: 1},
  dlt: {name: '大乐透 Super Lotto', N: 35, K: 5, xN: 12, xK: 2}
};

function parseHistory(tag, s) {
  // compact form: period|yymmdd|numbers  (two digits per ball, one per 排列5 digit)
  var out = [], recs = s.split(';');
  for (var i = 0; i < recs.length; i++) {
    var f = recs[i].split('|');
    var d = '20' + f[1].slice(0, 2) + '-' + f[1].slice(2, 4) + '-' + f[1].slice(4, 6);
    var m = [], x = [];
    if (tag === 'pl5') { for (var j = 0; j < 5; j++) m.push(+f[2][j]); }
    else {
      var L = LOTTO[tag];
      for (var j = 0; j < L.K; j++) m.push(+f[2].substr(2 * j, 2));
      for (var j = 0; j < L.xK; j++) x.push(+f[2].substr(2 * (L.K + j), 2));
    }
    out.push({p: f[0], d: d, m: m, x: x});
  }
  return out;
}

function mod10(v) { return ((v % 10) + 10) % 10; }

// ---- 排列5 rules: one digit per position, from the W draws before t
function p5Rules(H, t, W) {
  var w = H.slice(t - W, t).map(function (h) { return h.m; });
  var last = w[w.length - 1], prev = w[w.length - 2];
  var r = {repeat: last.slice(), hot: [], cold: [], neighbour: [], trend: [], sum_tail: []};
  var s = last.reduce(function (a, b) { return a + b; }, 0);
  for (var q = 0; q < 5; q++) {
    var c = new Array(10).fill(0), gap = new Array(10).fill(W + 1);
    for (var k = 0; k < w.length; k++) c[w[k][q]]++;
    for (var k = 1; k <= W; k++) { var dd = w[W - k][q]; if (gap[dd] === W + 1) gap[dd] = k; }
    var hb = 0, cb = 0;
    for (var d = 1; d < 10; d++) { if (c[d] > c[hb]) hb = d; if (gap[d] > gap[cb]) cb = d; }
    r.hot.push(hb); r.cold.push(cb);
    r.neighbour.push(mod10(last[q] + 1));
    r.trend.push(mod10(2 * last[q] - prev[q]));
    r.sum_tail.push(s % 10);
  }
  return r;
}

// ---- ball rules: K numbers from 1..N, from the W draws before t (key 'm' main or 'x' extra)
function ballRules(H, t, N, K, key, W, rng) {
  var w = H.slice(t - W, t).map(function (h) { return h[key]; });
  var c = new Array(N + 1).fill(0), gap = new Array(N + 1).fill(W + 1);
  for (var k = 0; k < w.length; k++) for (var j = 0; j < w[k].length; j++) c[w[k][j]]++;
  for (var k = 1; k <= W; k++) { var row = w[W - k]; for (var j = 0; j < row.length; j++) if (gap[row[j]] === W + 1) gap[row[j]] = k; }
  var all = []; for (var d = 1; d <= N; d++) all.push(d);
  var hot = all.slice().sort(function (a, b) { return (c[b] - c[a]) || (Math.min(gap[a], W) - Math.min(gap[b], W)) || (a - b); }).slice(0, K);
  var cold = all.slice().sort(function (a, b) { return (gap[b] - gap[a]) || (a - b); }).slice(0, K);
  var last = w[w.length - 1].slice().sort(function (a, b) { return a - b; });
  var nb = {};
  last.forEach(function (y) { [-1, 1].forEach(function (dd) { var v = y + dd; if (v >= 1 && v <= N && last.indexOf(v) < 0) nb[v] = 1; }); });
  var nbr = Object.keys(nb).map(Number).sort(function (a, b) { return a - b; });
  if (nbr.length >= K) nbr = nbr.slice(0, K);
  else nbr = nbr.concat(all.filter(function (v) { return nbr.indexOf(v) < 0 && last.indexOf(v) < 0; }).slice(0, K - nbr.length));
  var num = function (a, b) { return a - b; };
  var out = {hot: hot.sort(num), cold: cold.sort(num), repeat: last, neighbour: nbr.sort(num)};
  if (rng) {
    var pool = all.slice(), pick = [];
    for (var j = 0; j < K; j++) { var i = Math.floor(rng() * pool.length); pick.push(pool.splice(i, 1)[0]); }
    out.random = pick.sort(num);
  }
  return out;
}

function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    var t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function choose(n, k) { var r = 1; for (var i = 1; i <= k; i++) r = r * (n - k + i) / i; return r; }

// Backtest one rule. game: 'pl5' | 'ssq_red' | 'ssq_blue' | 'dlt_front' | 'dlt_back'
function backtest(HIST, game, rule, W, since) {
  since = since || '0';
  if (game === 'pl5') {
    var H = HIST.pl5, n = 0, hits = 0, exact = 0, dist = [0, 0, 0, 0, 0, 0];
    for (var t = W; t < H.length; t++) {
      if (H[t].p < since) continue;
      var pr = p5Rules(H, t, W)[rule];
      if (!pr) return null;
      var h = 0; for (var q = 0; q < 5; q++) if (pr[q] === H[t].m[q]) h++;
      n++; hits += h; dist[h]++; if (h === 5) exact++;
    }
    var rate = hits / (5 * n);
    var exp = []; for (var j = 0; j <= 5; j++) exp.push(n * choose(5, j) * Math.pow(0.1, j) * Math.pow(0.9, 5 - j));
    return {draws: n, unit: 'digits right per draw', mean: hits / n, chance: 0.5, hitRate: rate,
            z: (rate - 0.1) / Math.sqrt(0.09 / (5 * n)), exact: exact, dist: dist, expected: exp};
  }
  var g = {ssq_red: ['ssq', 33, 6, 'm'], ssq_blue: ['ssq', 16, 1, 'x'], dlt_front: ['dlt', 35, 5, 'm'], dlt_back: ['dlt', 12, 2, 'x']}[game];
  var H = HIST[g[0]], N = g[1], K = g[2], key = g[3];
  var rng = mulberry32(12345), n = 0, tot = 0, dist = new Array(K + 1).fill(0);
  for (var t = W; t < H.length; t++) {
    if (H[t].p < since) continue;
    var pr = ballRules(H, t, N, K, key, W, rng)[rule];
    if (!pr) return null;
    var o = 0; for (var j = 0; j < pr.length; j++) if (H[t][key].indexOf(pr[j]) >= 0) o++;
    n++; tot += o; dist[o]++;
  }
  var m = K * K / N, v = K * K / N * (N - K) / N * (N - K) / (N - 1);
  var exp = []; for (var j = 0; j <= K; j++) exp.push(n * choose(K, j) * choose(N - K, K - j) / choose(N, K));
  return {draws: n, unit: 'numbers right per draw', mean: tot / n, chance: m, z: (tot / n - m) / Math.sqrt(v / n), dist: dist, expected: exp};
}

// Draw finder: which official draws do these numbers match?
function parseNumbers(line) {
  var s = line.trim();
  if (/^\d{5}$/.test(s)) return {kind: 'pl5', m: s.split('').map(Number)};
  var nums = (s.match(/\d+/g) || []).map(Number);
  return {kind: null, m: nums};
}

function findDraw(HIST, tag, nums) {
  var H = HIST[tag], K = LOTTO[tag].K, want = nums.slice(0, K), res = [];
  for (var i = 0; i < H.length; i++) {
    var m = H[i].m, o;
    if (tag === 'pl5') { o = 0; for (var q = 0; q < 5; q++) if (m[q] === want[q]) o++; }
    else { o = 0; for (var j = 0; j < want.length; j++) if (m.indexOf(want[j]) >= 0) o++; }
    res.push([o, i]);
  }
  res.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
  return res;
}

// Find the consecutive run of official draws that best matches a pasted list of draws
function findRun(HIST, tag, rows) {
  var H = HIST[tag], best = null;
  var key = function (m) { return tag === 'pl5' ? m.join('') : m.slice().sort(function (a, b) { return a - b; }).join(','); };
  var want = rows.map(key);
  var hk = H.map(function (h) { return key(h.m); });
  for (var off = 0; off + rows.length <= H.length; off++) {
    var c = 0; for (var i = 0; i < rows.length; i++) if (hk[off + i] === want[i]) c++;
    if (!best || c > best.matches) best = {start: off, matches: c};
  }
  return best;
}

if (typeof module !== 'undefined') module.exports = {LOTTO: LOTTO, parseHistory: parseHistory, p5Rules: p5Rules, ballRules: ballRules, backtest: backtest, findDraw: findDraw, findRun: findRun, parseNumbers: parseNumbers};
