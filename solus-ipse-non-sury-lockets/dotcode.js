/* DotCode encoder + decoder (ASCII subset) for the SOLUS IPSE NON / SURY medallion report.
 *
 * Structure follows AIM ISS DotCode rev 4.0 as implemented in zint (backend/dotcode.c, BSD licence):
 * the 113 nine-dot codeword patterns, Reed-Solomon over GF(113) with primitive element 3,
 * the dot folding order, the four data masks, the Annex A mask score, and the Annex F
 * code-set rules (sets A, B, C; no binary, ECI or macro support needed here).
 *
 * One switch matters for the medallions: zint and BWIPP put an FNC1 in front of non-GS1 data
 * that starts with two digits. The TEC-IT online generator does not, and neither do the medallions.
 * encode(text, {leadingFNC1:false}) reproduces TEC-IT's output (default); leadingFNC1:true gives zint/BWIPP's.
 */
(function (root) {
  'use strict';
  var PAT = [0x155,0x0ab,0x0ad,0x0b5,0x0d5,0x156,0x15a,0x16a,0x1aa,0x0ae,0x0b6,0x0ba,0x0d6,0x0da,0x0ea,0x12b,0x12d,0x135,0x14b,0x14d,
    0x153,0x159,0x165,0x169,0x195,0x1a5,0x1a9,0x057,0x05b,0x05d,0x06b,0x06d,0x075,0x097,0x09b,0x09d,0x0a7,0x0b3,0x0b9,0x0cb,
    0x0cd,0x0d3,0x0d9,0x0e5,0x0e9,0x12e,0x136,0x13a,0x14e,0x15c,0x166,0x16c,0x172,0x174,0x196,0x19a,0x1a6,0x1ac,0x1b2,0x1b4,
    0x1ca,0x1d2,0x1d4,0x05e,0x06e,0x076,0x07a,0x09e,0x0bc,0x0ce,0x0dc,0x0e6,0x0ec,0x0f2,0x0f4,0x117,0x11b,0x11d,0x127,0x133,
    0x139,0x147,0x163,0x171,0x18b,0x18d,0x193,0x199,0x1a3,0x1b1,0x1c5,0x1c9,0x1d1,0x02f,0x037,0x03b,0x03d,0x04f,0x067,0x073,
    0x079,0x08f,0x0c7,0x0e3,0x0f1,0x11e,0x13c,0x178,0x18e,0x19c,0x1b8,0x1c6,0x1cc];
  var INV = {}; PAT.forEach(function (p, i) { INV[p] = i; });
  var GF = 113, MASKSTEP = [0, 3, 7, 17];
  var EXP = [], LOG = [];
  (function () { var x = 1; for (var i = 0; i < GF - 1; i++) { EXP[i] = x; LOG[x] = i; x = x * 3 % GF; } for (i = GF - 1; i < 2 * GF; i++) EXP[i] = EXP[i - (GF - 1)]; })();
  function mod(a) { a %= GF; return a < 0 ? a + GF : a; }
  function inv(a) { return EXP[(GF - 1 - LOG[a]) % (GF - 1)]; }
  function powm(b, e) { var r = 1; b = mod(b); while (e > 0) { if (e & 1) r = r * b % GF; b = b * b % GF; e >>= 1; } return r; }

  var GEN = {};
  function generator(nc) {           // roots 3^1 .. 3^nc (matches zint's coefficient table)
    if (GEN[nc]) return GEN[nc];
    var g = [1];
    for (var i = 1; i <= nc; i++) {
      var root = EXP[i], ng = new Array(g.length + 1).fill(0);
      for (var j = 0; j < g.length; j++) { ng[j] = mod(ng[j] + g[j]); ng[j + 1] = mod(ng[j + 1] - g[j] * root); }
      g = ng;
    }
    return (GEN[nc] = g);
  }
  // zint dc_rsencode, including interleaving into `step` blocks for long symbols
  function rsencode(nd, nc, wd) {
    var nw = nd + nc, step = Math.floor((nw + GF - 2) / (GF - 1));
    for (var start = 0; start < step; start++) {
      var ND = Math.floor((nd - start + step - 1) / step), NW = Math.floor((nw - start + step - 1) / step), NC = NW - ND;
      var base = start + ND * step, c = generator(NC), i, j, k;
      for (i = 0; i < NC; i++) wd[base + i * step] = 0;
      for (i = 0; i < ND; i++) {
        k = (wd[start + i * step] + wd[base]) % GF;
        for (j = 0; j < NC - 1; j++) wd[base + j * step] = (GF - (c[j + 1] * k) % GF + wd[base + (j + 1) * step]) % GF;
        wd[base + (NC - 1) * step] = (GF - (c[NC] * k) % GF) % GF;
      }
      for (i = 0; i < NC; i++) if (wd[base + i * step]) wd[base + i * step] = GF - wd[base + i * step];
    }
  }

  // ---------------------------------------------------------------- Annex F encodation (ASCII)
  function isd(s, p) { return p < s.length && s.charCodeAt(p) >= 48 && s.charCodeAt(p) <= 57; }
  function twodig(s, p) { return isd(s, p) && isd(s, p + 1); }
  function datumA(s, p) { return p < s.length && s.charCodeAt(p) <= 95; }
  function datumB(s, p) {
    if (p >= s.length) return 0;
    var c = s.charCodeAt(p);
    if (c >= 32 && c <= 127) return 1;
    if (c === 9 || c === 28 || c === 29 || c === 30) return 1;
    if (p + 1 < s.length && c === 13 && s.charCodeAt(p + 1) === 10) return 2;
    return 0;
  }
  function aheadC(s, p) { var n = 0; for (var i = p; i < s.length && twodig(s, i); i += 2) n++; return n; }
  function tryC(s, p) { if (isd(s, p)) { var a = aheadC(s, p); if (a > aheadC(s, p + 1)) return a; } return 0; }
  function aheadA(s, p) { var n = 0; for (var i = p; i < s.length && datumA(s, i) && tryC(s, i) < 2; i++) n++; return n; }
  function aheadB(s, p) { var n = 0, i = p, inc; while (i < s.length && (inc = datumB(s, i)) && tryC(s, i) < 2) { n++; i += inc; } return { chars: i - p, nx: n }; }
  function bval(s, p) {           // value of the char(s) at p in code set B; returns [value, charsConsumed]
    var c = s.charCodeAt(p);
    if (c >= 32) return [c - 32, 1];
    if (c === 13) return [96, 2];
    return [{ 9: 97, 28: 98, 29: 99, 30: 100 }[c], 1];
  }
  function encodeMessage(s, opt) {
    var cw = [], p = 0, mode = 'C', i, n;
    for (i = 0; i < s.length; i++) if (s.charCodeAt(i) > 127) throw new Error('only ASCII (0-127) is supported here');
    if (opt.leadingFNC1 && s.length >= 2 && twodig(s, 0)) cw.push(107);
    else if ('\x09\x1c\x1d\x1e'.indexOf(s[0]) >= 0 && s.length) { cw.push(101, s.charCodeAt(0) + 64); mode = 'A'; p = 1; }
    while (p < s.length) {
      if (mode === 'C') {
        if (p + 9 < s.length && s[p] === '1' && s[p + 1] === '7' && s[p + 8] === '1' && s[p + 9] === '0' && /^\d{6}$/.test(s.substr(p + 2, 6))) {
          cw.push(100, +s.substr(p + 2, 2), +s.substr(p + 4, 2), +s.substr(p + 6, 2)); p += 10; continue;
        }
        if (twodig(s, p)) { cw.push(+s.substr(p, 2)); p += 2; continue; }
        var m = aheadA(s, p), b = aheadB(s, p);
        if (m > b.chars) { cw.push(101); mode = 'A'; }
        else if (b.nx >= 1 && b.nx <= 4) {
          cw.push(101 + b.nx);
          for (i = 0; i < b.nx; i++) { var v = bval(s, p); cw.push(v[0]); p += v[1]; }
        } else { cw.push(106); mode = 'B'; }
        continue;
      }
      if (mode === 'B') {
        n = tryC(s, p);
        if (n >= 2) {
          if (n <= 4) { cw.push(103 + (n - 2)); for (i = 0; i < n; i++) { cw.push(+s.substr(p, 2)); p += 2; } }
          else { cw.push(106); mode = 'C'; }
          continue;
        }
        if (datumB(s, p) && !(p === 0 && s.charCodeAt(p) < 32 && s.charCodeAt(p) !== 13)) { var w = bval(s, p); cw.push(w[0]); p += w[1]; continue; }
        if (aheadA(s, p) === 1) { cw.push(101); var c = s.charCodeAt(p); cw.push(c < 32 ? c + 64 : c - 32); p++; }
        else { cw.push(102); mode = 'A'; }
        continue;
      }
      // mode A
      n = tryC(s, p);
      if (n >= 2) {
        if (n <= 4) { cw.push(103 + (n - 2)); for (i = 0; i < n; i++) { cw.push(+s.substr(p, 2)); p += 2; } }
        else { cw.push(106); mode = 'C'; }
        continue;
      }
      if (datumA(s, p)) { var ca = s.charCodeAt(p); cw.push(ca < 32 ? ca + 64 : ca - 32); p++; continue; }
      var bb = aheadB(s, p);
      if (bb.nx >= 1 && bb.nx <= 6) { cw.push(95 + bb.nx); for (i = 0; i < bb.nx; i++) { var u = bval(s, p); cw.push(u[0]); p += u[1]; } }
      else { cw.push(102); mode = 'B'; }
    }
    return { cw: cw, mode: mode };
  }

  // ---------------------------------------------------------------- symbol geometry
  function sizeFor(minArea) {          // zint dc_height_width, automatic sizing (3:2)
    var h = Math.sqrt(minArea * 0.666), w = Math.sqrt(minArea * 1.5);
    var height = Math.floor(h), width = Math.floor(w);
    if (((width + height) & 1) === 1) { if (width * height < minArea) { width++; height++; } }
    else if (h * width < w * height) {
      width++;
      if (width * height < minArea) { width--; height++; if (width * height < minArea) width += 2; }
    } else {
      height++;
      if (width * height < minArea) { width++; height--; if (width * height < minArea) height += 2; }
    }
    return [height, width];
  }
  function isCorner(c, r, H, W) {
    if (c === 0 && r === 0) return true;
    if (H & 1) { if ((c === W - 2 && r === 0) || (c === W - 1 && r === 1)) return true; }
    else if (c === W - 1 && r === 0) return true;
    if (H & 1) { if (c === 0 && r === H - 1) return true; }
    else if ((c === 0 && r === H - 2) || (c === 1 && r === H - 1)) return true;
    if ((c === W - 2 && r === H - 1) || (c === W - 1 && r === H - 2)) return true;
    return false;
  }
  // order[k] = [row, col] of the k-th bit of the dot stream (inverse of zint dc_fold_dotstream)
  function foldOrder(H, W) {
    var order = [], r, c, flat;
    if (H & 1) {
      for (r = 0; r < H; r++) for (c = 0; c < W; c++) if (!((c + r) & 1) && !isCorner(c, r, H, W)) order.push([H - r - 1, c]);
      flat = [W - 2, H * W - 2, 2 * W - 1, (H - 1) * W - 1, 0, (H - 1) * W];
    } else {
      for (c = 0; c < W; c++) for (r = 0; r < H; r++) if (!((c + r) & 1) && !isCorner(c, r, H, W)) order.push([r, c]);
      flat = [(H - 1) * W - 1, (H - 2) * W, H * W - 2, (H - 1) * W + 1, W - 1, 0];
    }
    flat.forEach(function (f) { order.push([Math.floor(f / W), f % W]); });
    return order;
  }
  function forceCorners(g, H, W) {
    var cells = (W & 1) ? [0, W - 1, (H - 2) * W, (H - 1) * W - 1, (H - 1) * W + 1, H * W - 2]
                        : [0, W - 2, 2 * W - 1, (H - 1) * W - 1, (H - 1) * W, H * W - 2];
    cells.forEach(function (f) { g[Math.floor(f / W)][f % W] = 1; });
  }
  function dot(g, H, W, x, y) { return x >= 0 && x < W && y >= 0 && y < H && g[y][x] === 1; }
  function score(g, H, W) {          // zint dc_score_array (Annex A)
    function clrCol(x) { for (var y = x & 1; y < H; y += 2) if (dot(g, H, W, x, y)) return false; return true; }
    function clrRow(y) { for (var x = y & 1; x < W; x += 2) if (dot(g, H, W, x, y)) return false; return true; }
    function pen(n, N, clr) { var pe = 0, loc = 0; for (var i = 1; i < n - 1; i++) { if (clr(i)) loc = loc ? loc * N : N; else if (loc) { pe += loc; loc = 0; } } return pe + loc; }
    var penalty = pen(H, W, clrRow) + pen(W, H, clrCol);
    function edge(list, mult) {
      var sum = 0, first = -1, last = -1;
      list.forEach(function (q) { if (dot(g, H, W, q[0], q[1])) { if (first < 0) first = q[2]; last = q[2]; sum++; } });
      return sum === 0 ? null : (sum + last - first) * mult;
    }
    var top = [], bot = [], left = [], right = [], x, y;
    for (x = 0; x < W; x += 2) top.push([x, 0, x]);
    for (x = W & 1; x < W; x += 2) bot.push([x, H - 1, x]);
    for (y = 0; y < H; y += 2) left.push([0, y, y]);
    for (y = H & 1; y < H; y += 2) right.push([W - 1, y, y]);
    var e = [edge(top, H), edge(bot, H), edge(left, W), edge(right, W)];
    if (e.indexOf(null) >= 0) return -99999;
    var worst = Math.min.apply(null, e), sum = 0;
    for (y = 0; y < H; y++) for (x = y & 1; x < W; x += 2) {
      if (!dot(g, H, W, x - 1, y - 1) && !dot(g, H, W, x + 1, y - 1) && !dot(g, H, W, x - 1, y + 1) && !dot(g, H, W, x + 1, y + 1) &&
          (!dot(g, H, W, x, y) || (!dot(g, H, W, x - 2, y) && !dot(g, H, W, x, y - 2) && !dot(g, H, W, x + 2, y) && !dot(g, H, W, x, y + 2)))) sum++;
    }
    return worst - sum * sum - penalty;
  }
  function render(cwData, ecc, mask, H, W) {
    var dl = cwData.length, mc = [mask], w = 0, i;
    for (i = 0; i < dl; i++) { mc.push((w + cwData[i]) % GF); w += MASKSTEP[mask]; }
    for (i = 0; i < ecc; i++) mc.push(0);
    rsencode(dl + 1, ecc, mc);
    var bits = [(mask >> 1) & 1, mask & 1];
    for (i = 1; i < mc.length; i++) for (var b = 8; b >= 0; b--) bits.push((PAT[mc[i]] >> b) & 1);
    var nd = Math.floor(H * W / 2);
    while (bits.length < nd) bits.push(1);
    var g = []; for (var r = 0; r < H; r++) g.push(new Array(W).fill(0));
    foldOrder(H, W).forEach(function (rc, k) { g[rc[0]][rc[1]] = bits[k]; });
    return { grid: g, masked: mc };
  }

  function encode(text, opt) {
    opt = opt || {};
    var em = encodeMessage(text, opt), cw = em.cw.slice(), mode = em.mode;
    var dl = cw.length, ecc = 3 + Math.floor(dl / 2);
    var minArea = (9 * (dl + ecc) + 2) * 2, hw = opt.size || sizeFor(minArea), H = hw[0], W = hw[1];
    var nd = Math.floor(H * W / 2), i = dl;
    while (9 * (i + 1 + 3 + Math.floor((i + 1) / 2)) + 2 <= nd) i++;
    var padding = i - dl;
    for (var k = 0; k < padding; k++) { cw.push(106); mode = mode === 'C' ? 'B' : 'C'; }
    dl = cw.length; ecc = 3 + Math.floor(dl / 2);
    var best = -1, bestScore = -Infinity, scores = [], m, R;
    if (opt.mask != null) best = opt.mask;
    else {
      for (m = 0; m < 4; m++) { R = render(cw, ecc, m, H, W); scores[m] = score(R.grid, H, W); if (scores[m] >= bestScore) { bestScore = scores[m]; best = m; } }
      if (bestScore <= nd) {
        for (m = 0; m < 4; m++) { R = render(cw, ecc, m, H, W); forceCorners(R.grid, H, W); scores[m + 4] = score(R.grid, H, W); if (scores[m + 4] >= bestScore) { bestScore = scores[m + 4]; best = m + 4; } }
      }
    }
    R = render(cw, ecc, best % 4, H, W);
    if (best >= 4) forceCorners(R.grid, H, W);
    return { grid: R.grid, H: H, W: W, mask: best, scores: scores, data: cw, ecc: ecc, masked: R.masked };
  }

  // ---------------------------------------------------------------- decoding
  function syndromes(cw, nc) { var S = []; for (var i = 1; i <= nc; i++) { var x = EXP[i], v = 0; for (var j = 0; j < cw.length; j++) v = (v * x + cw[j]) % GF; S.push(v); } return S; }
  function pmul(a, b) { var r = new Array(a.length + b.length - 1).fill(0); for (var i = 0; i < a.length; i++) for (var j = 0; j < b.length; j++) r[i + j] = (r[i + j] + a[i] * b[j]) % GF; return r; }
  function rsCorrect(cw, nc, eras) {
    var n = cw.length; eras = eras || [];
    if (eras.length > nc) return null;
    var S = syndromes(cw, nc);
    if (!S.some(Boolean) && !eras.length) return { out: cw.slice(), pos: [] };
    var Lam = [1];
    eras.forEach(function (p) { Lam = pmul(Lam, [1, mod(-EXP[n - 1 - p])]); });
    var C = Lam.slice(), B = Lam.slice(), L = eras.length, m = 1, b = 1, k, i;
    for (k = eras.length; k < nc; k++) {
      var d = S[k];
      for (i = 1; i <= L; i++) if (i < C.length) d = (d + C[i] * S[k - i]) % GF;
      if (d === 0) { m++; continue; }
      var coef = d * inv(b) % GF, T = C.slice(), sh = new Array(m).fill(0).concat(B);
      while (C.length < sh.length) C.push(0);
      for (i = 0; i < sh.length; i++) C[i] = mod(C[i] - coef * sh[i]);
      if (2 * L <= k + eras.length) { L = k + 1 + eras.length - L; B = T; b = d; m = 1; } else m++;
    }
    while (C.length > 1 && C[C.length - 1] === 0) C.pop();
    var pos = [];
    for (i = 0; i < n; i++) { var Xi = EXP[(GF - 1 - (n - 1 - i) % (GF - 1)) % (GF - 1)], v = 0; for (var j = 0; j < C.length; j++) v = (v + C[j] * powm(Xi, j)) % GF; if (v === 0) pos.push(i); }
    if (pos.length !== C.length - 1) return null;
    if (2 * (pos.length - eras.length) + eras.length > nc) return null;
    var Om = pmul(S, C).slice(0, nc), dC = []; for (i = 1; i < C.length; i++) dC.push(i * C[i] % GF);
    var out = cw.slice();
    for (var q = 0; q < pos.length; q++) {
      var pI = pos[q], X = EXP[(n - 1 - pI) % (GF - 1)], Xinv = inv(X), om = 0, dl = 0;
      for (i = 0; i < Om.length; i++) om = (om + Om[i] * powm(Xinv, i)) % GF;
      for (i = 0; i < dC.length; i++) dl = (dl + dC[i] * powm(Xinv, i)) % GF;
      if (dl === 0) return null;
      out[pI] = mod(out[pI] - mod(-om * inv(dl)));
    }
    if (syndromes(out, nc).some(Boolean)) return null;
    return { out: out, pos: pos };
  }
  function interpret(data) {
    var out = '', trace = [], mode = 'C', sB = 0, sC = 0, sA = 0, first = true, gs1 = null;
    for (var i = 0; i < data.length; i++) {
      var v = data[i], cur = sB ? 'B' : sC ? 'C' : sA ? 'A' : mode, t = '';
      if (cur === 'C') {
        if (v < 100) { t = 'digits "' + (v < 10 ? '0' : '') + v + '"'; out += (v < 10 ? '0' : '') + v; if (first && gs1 === null) gs1 = true; }
        else if (v === 100) { t = '(17)…(10) macro'; }
        else if (v === 101) { mode = 'A'; t = 'Latch A'; }
        else if (v >= 102 && v <= 105) { sB = v - 101; t = 'Shift B ×' + sB; trace.push([v, cur, t]); first = false; continue; }
        else if (v === 106) { mode = 'B'; t = 'Latch B'; }
        else if (v === 107) { t = first ? 'FNC1 (first: plain data starting with digits)' : 'FNC1 (GS)'; if (first) gs1 = false; else out += '\x1d'; }
        else t = ['FNC2', 'FNC3', 'Upper Shift A', 'Upper Shift B', 'Binary Latch'][v - 108];
        if (sC && v < 100) sC--;
      } else if (cur === 'B') {
        if (v < 96) { t = '"' + String.fromCharCode(v + 32) + '"'; out += String.fromCharCode(v + 32); }
        else if (v === 96) { t = 'CR LF'; out += '\r\n'; }
        else if (v <= 100) { t = ['HT', 'FS', 'GS', 'RS'][v - 97]; out += '\x09\x1c\x1d\x1e'[v - 97]; }
        else if (v === 101) { sA = 1; t = 'Shift A'; }
        else if (v === 102) { mode = 'A'; t = 'Latch A'; }
        else if (v <= 105) { sC = v - 101; t = 'Shift C ×' + sC; }
        else if (v === 106) { mode = 'C'; t = 'Latch C (or pad)'; }
        else if (v === 107) { t = 'FNC1'; out += '\x1d'; }
        else t = 'special ' + v;
        if (sB && !(v >= 103 && v <= 105)) sB--;
      } else if (cur === 'A') {
        if (v < 64) { t = '"' + String.fromCharCode(v + 32) + '"'; out += String.fromCharCode(v + 32); }
        else if (v < 96) { t = 'ctrl ' + (v - 64); out += String.fromCharCode(v - 64); }
        else if (v === 102) { mode = 'B'; t = 'Latch B'; }
        else if (v === 106) { mode = 'C'; t = 'Latch C'; }
        else t = 'special ' + v;
        if (sA) sA--;
      } else t = 'binary';
      trace.push([v, cur, t]); first = false;
    }
    return { text: out, trace: trace, gs1: gs1 };
  }
  function decode(grid) {
    var H = grid.length, W = grid[0].length, nd = Math.floor(H * W / 2), order = foldOrder(H, W);
    var bits = order.map(function (rc) { return grid[rc[0]][rc[1]] ? 1 : 0; });
    var dl = 1; while (9 * ((dl + 1) + 3 + Math.floor((dl + 1) / 2)) + 2 <= nd) dl++;
    var ncw = dl + 3 + Math.floor(dl / 2), nc = ncw - dl, mask = bits[0] * 2 + bits[1], cws = [], bad = [];
    for (var k = 0; k < ncw; k++) {
      var p = 0; for (var b = 0; b < 9; b++) p = p * 2 + (bits[2 + 9 * k + b] || 0);
      if (p in INV) cws.push(INV[p]); else { cws.push(0); bad.push(k); }
    }
    var full = [mask].concat(cws), fix = rsCorrect(full, nc, bad.map(function (x) { return x + 1; }));
    var use = fix ? fix.out : full, data = [];
    for (var j = 0; j < dl; j++) data.push(mod(use[1 + j] - j * MASKSTEP[use[0]]));
    var it = interpret(data);
    return { H: H, W: W, mask: mask, codewords: cws, badPatterns: bad, dataLen: dl, eccLen: nc, ok: !!fix,
             corrected: fix ? fix.pos.map(function (x) { return x - 1; }) : null, data: data, text: it.text, trace: it.trace, gs1: it.gs1, order: order, bits: bits };
  }
  var api = { encode: encode, decode: decode, encodeMessage: encodeMessage, foldOrder: foldOrder, PAT: PAT, score: score };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.DotCode = api;
})(this);
