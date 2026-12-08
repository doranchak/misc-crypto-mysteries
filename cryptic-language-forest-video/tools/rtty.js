/* RTTY (ITA2 Baudot) encoder / decoder used by the report.
   Works in the browser (window.RTTY) and in node (module.exports).
   Bits: 1 start (space), 5 data bits LSB first (1 = mark), 1.5 stop bits (mark).
   Idle line = mark. */
(function (root) {
  "use strict";
  // index = 5-bit code value (bit 0 = first data bit on the air)
  var LTRS = ["\0", "E", "\n", "A", " ", "S", "I", "U", "\r", "D", "R", "J", "N", "F", "C", "K",
              "T", "Z", "L", "W", "H", "Y", "P", "Q", "O", "B", "G", "<FIGS>", "M", "X", "V", "<LTRS>"];
  // ITA2 figures; F, G, H have no ITA2 meaning: US-TTY ! & # are used for them
  var FIGS_ITA2 = ["\0", "3", "\n", "-", " ", "'", "8", "7", "\r", "\u0005", "4", "\u0007", ",", "!", ":", "(",
                   "5", "+", ")", "2", "#", "6", "0", "1", "9", "?", "&", "<FIGS>", ".", "/", "=", "<LTRS>"];
  var FIGS_US = ["\0", "3", "\n", "-", " ", "\u0007", "8", "7", "\r", "$", "4", "'", ",", "!", ":", "(",
                 "5", "\"", ")", "2", "#", "6", "0", "1", "9", "?", "&", "<FIGS>", ".", "/", ";", "<LTRS>"];
  var FIGS_CODE = 27, LTRS_CODE = 31;

  function figsTable(variant) { return variant === "us" ? FIGS_US : FIGS_ITA2; }

  /* text -> list of {code, ch, shift} ; inserts LTRS/FIGS as needed */
  function textToCodes(text, variant, opts) {
    opts = opts || {};
    var F = figsTable(variant), out = [], shift = opts.startShift === undefined ? "L" : opts.startShift;
    if (opts.leadingLtrs) { out.push({ code: LTRS_CODE, ch: "<LTRS>", shift: "L" }); shift = "L"; }
    text = text.toUpperCase().replace(/\r\n|\r|\n/g, "\r\n");
    var skipped = [];
    for (var i = 0; i < text.length; i++) {
      var c = text[i], li = LTRS.indexOf(c), fi = F.indexOf(c);
      if (c === " " || c === "\r" || c === "\n") { out.push({ code: LTRS.indexOf(c), ch: c, shift: shift || "L" }); continue; }
      if (li > 0 && li !== FIGS_CODE && li !== LTRS_CODE) {
        if (shift !== "L") { out.push({ code: LTRS_CODE, ch: "<LTRS>", shift: "L" }); shift = "L"; }
        out.push({ code: li, ch: c, shift: "L" });
      } else if (fi > 0 && fi !== FIGS_CODE && fi !== LTRS_CODE) {
        if (shift !== "F") { out.push({ code: FIGS_CODE, ch: "<FIGS>", shift: "F" }); shift = "F"; }
        out.push({ code: fi, ch: c, shift: "F" });
        if (opts.unshiftAfterFigs) {            // back to LTRS as soon as the figure run ends
          var nx = text[i + 1], nfi = nx === undefined ? -1 : F.indexOf(nx);
          var nextIsFig = nx !== undefined && nx !== " " && nx !== "\r" && nx !== "\n" && nfi > 0 && LTRS.indexOf(nx) <= 0;
          if (!nextIsFig) { out.push({ code: LTRS_CODE, ch: "<LTRS>", shift: "L" }); shift = "L"; }
        }
      } else skipped.push(c);
    }
    if (opts.trailingLtrs && shift !== "L") out.push({ code: LTRS_CODE, ch: "<LTRS>", shift: "L" });
    out.skipped = skipped;
    return out;
  }

  /* list of codes -> text (shift-aware) */
  function codesToText(codes, variant) {
    var F = figsTable(variant), sh = "L", s = "";
    for (var i = 0; i < codes.length; i++) {
      var c = codes[i];
      if (c === LTRS_CODE) { sh = "L"; continue; }
      if (c === FIGS_CODE) { sh = "F"; continue; }
      var ch = (sh === "L" ? LTRS : F)[c];
      if (ch === "\0") continue;
      s += ch;
    }
    return s.replace(/\r\n|\n\r/g, "\n").replace(/\r/g, "\n");
  }

  function bitsOf(code) { var b = []; for (var k = 0; k < 5; k++) b.push((code >> k) & 1); return b; }

  /* synthesise phase-continuous AFSK */
  function synth(codes, p) {
    var sr = p.sampleRate || 48000, baud = p.baud || 45.45, mark = p.mark, space = p.space;
    var stop = p.stopBits || 1.5, lead = p.leadSec == null ? 0.45 : p.leadSec, tail = p.tailSec == null ? 0.5 : p.tailSec;
    var amp = p.amp || 0.6;
    var segs = [[1, lead * baud]];               // [bit value, duration in bits]
    codes.forEach(function (c) {
      segs.push([0, 1]);
      bitsOf(c).forEach(function (b) { segs.push([b, 1]); });
      segs.push([1, stop]);
    });
    segs.push([1, tail * baud]);
    var total = 0; segs.forEach(function (s) { total += s[1]; });
    var n = Math.ceil(total / baud * sr), y = new Float32Array(n), ph = 0, i = 0, tbits = 0;
    segs.forEach(function (s) {
      var end = Math.round((tbits + s[1]) / baud * sr), f = s[0] ? mark : space;
      for (; i < end && i < n; i++) { ph += 2 * Math.PI * f / sr; y[i] = amp * Math.sin(ph); }
      tbits += s[1];
    });
    var ramp = Math.min(n, Math.round(sr * 0.01));   // 10 ms fade in/out
    for (var k = 0; k < ramp; k++) { y[k] *= k / ramp; y[n - 1 - k] *= k / ramp; }
    return y;
  }

  /* tone envelope by quadrature mixing + boxcar low-pass of width w samples */
  function envelope(x, sr, f, w) {
    var n = x.length, I = new Float64Array(n + 1), Q = new Float64Array(n + 1), w0 = 2 * Math.PI * f / sr;
    for (var i = 0; i < n; i++) { I[i + 1] = I[i] + x[i] * Math.cos(w0 * i); Q[i + 1] = Q[i] + x[i] * Math.sin(w0 * i); }
    var e = new Float32Array(n), h = w >> 1;
    for (i = 0; i < n; i++) {
      var a = Math.max(0, i - h), b = Math.min(n, i + h + 1);
      var ii = I[b] - I[a], qq = Q[b] - Q[a];
      e[i] = Math.sqrt(ii * ii + qq * qq) / (b - a);
    }
    return e;
  }

  /* demodulate + asynchronous UART. returns {disc, chars, text} */
  function decode(x, sr, p) {
    p = p || {};
    var mark = p.mark, space = p.space, baud = p.baud || 45.45, variant = p.variant || "ita2";
    var w = Math.max(3, Math.round(sr * (p.filterSec || 0.010)));
    var em = envelope(x, sr, mark, w), es = envelope(x, sr, space, w);
    var n = x.length, d = new Float32Array(n), lvl = new Float32Array(n), peak = 0;
    for (var i = 0; i < n; i++) { d[i] = em[i] - es[i]; lvl[i] = em[i] + es[i]; if (lvl[i] > peak) peak = lvl[i]; }
    var squelch = (p.squelch == null ? 0.25 : p.squelch) * peak;
    var bit = sr / baud, chars = [], sh = "L", F = figsTable(variant);
    i = 1;
    while (i < n - Math.ceil(7.5 * bit)) {
      if (!(d[i - 1] > 0 && d[i] <= 0) || lvl[i] < squelch) { i++; continue; }
      var mid = i + bit / 2;
      if (d[Math.floor(mid)] > 0) { i++; continue; }        // glitch, not a start bit
      var code = 0, samples = [];
      for (var k = 0; k < 5; k++) {
        var v = d[Math.floor(mid + (k + 1) * bit)];
        samples.push(v);
        if (v > 0) code |= 1 << k;
      }
      var stopOk = d[Math.floor(mid + 6 * bit)] > 0;
      var ch;
      if (code === LTRS_CODE) { sh = "L"; ch = "<LTRS>"; }
      else if (code === FIGS_CODE) { sh = "F"; ch = "<FIGS>"; }
      else ch = (sh === "L" ? LTRS : F)[code];
      chars.push({ t: i / sr, code: code, ch: ch, shift: sh, stopOk: stopOk, samples: samples });
      i = Math.floor(mid + 6 * bit);
    }
    return { disc: d, level: lvl, chars: chars, text: codesToText(chars.map(function (c) { return c.code; }), variant) };
  }

  function wavBytes(y, sr) {               // mono 16-bit PCM WAV
    var n = y.length, buf = new ArrayBuffer(44 + 2 * n), v = new DataView(buf);
    function s(o, t) { for (var i = 0; i < t.length; i++) v.setUint8(o + i, t.charCodeAt(i)); }
    s(0, "RIFF"); v.setUint32(4, 36 + 2 * n, true); s(8, "WAVE"); s(12, "fmt ");
    v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
    v.setUint32(24, sr, true); v.setUint32(28, sr * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
    s(36, "data"); v.setUint32(40, 2 * n, true);
    for (var i = 0; i < n; i++) v.setInt16(44 + 2 * i, Math.max(-1, Math.min(1, y[i])) * 32767, true);
    return buf;
  }

  function parseWav(buf) {                 // PCM 16-bit WAV -> {sr, x (mono Float32)}
    var v = new DataView(buf), o = 12, sr = 0, ch = 1, bps = 16, data = null;
    while (o < v.byteLength - 8) {
      var id = String.fromCharCode(v.getUint8(o), v.getUint8(o + 1), v.getUint8(o + 2), v.getUint8(o + 3)), len = v.getUint32(o + 4, true);
      if (id === "fmt ") { ch = v.getUint16(o + 10, true); sr = v.getUint32(o + 12, true); bps = v.getUint16(o + 22, true); }
      if (id === "data") { data = [o + 8, len]; break; }
      o += 8 + len + (len & 1);
    }
    var avail = v.byteLength - data[0];        // streamed WAVs may declare a bogus length
    if (data[1] > avail || data[1] === 0) data[1] = avail;
    var nfr = Math.floor(data[1] / (2 * ch)), x = new Float32Array(nfr);
    for (var i = 0; i < nfr; i++) { var s = 0; for (var c = 0; c < ch; c++) s += v.getInt16(data[0] + 2 * (i * ch + c), true); x[i] = s / ch / 32768; }
    return { sr: sr, x: x };
  }

  var api = { LTRS: LTRS, FIGS_ITA2: FIGS_ITA2, FIGS_US: FIGS_US, textToCodes: textToCodes, codesToText: codesToText,
              bitsOf: bitsOf, synth: synth, decode: decode, wavBytes: wavBytes, parseWav: parseWav };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.RTTY = api;
})(this);
