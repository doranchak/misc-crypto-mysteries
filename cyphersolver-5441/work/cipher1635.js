/* The 1635 general cipher of Philip IV's secretariat (AHNOB SANTA CRUZ C.53 D.1, fol. 90),
   as transcribed by Craig Vander Galien (CC BY 4.0). Plain JS encoder/decoder for this report.
   Signs are written with the transcription labels of that edition (e.g. Uhook, q_i, tt, 186, xa).
   Operators: X^ = final vowel e, X< = final vowel a, X% = final vowel o, X^I = cancelled (null).
   Used both in index.html and by work/test_roundtrip.js (node). */
(function (root) {
  'use strict';
  var C = {};
  var VOW = 'aeiou';

  function strip(s) {
    return s.toLowerCase().replace(/ç/g, 'z').normalize('NFD').replace(/[̀-ͯ]/g, '');
  }
  // compare texts modulo period spelling: u=v, b=v, ç=z, y=i, j=i, ñ=n, h dropped
  C.loose = function (s) {
    return strip(s).replace(/[^a-z]/g, '').replace(/v/g, 'u').replace(/b/g, 'u')
      .replace(/[yj]/g, 'i').replace(/h/g, '').replace(/ñ/g, 'n');
  };

  C.init = function (alpha, nomen) {
    C.val = {};      // sign -> value
    C.kind = {};     // sign -> letter|syllable|word|null
    C.letter = {};   // letter -> [signs]
    C.syl = {};      // syllable -> [signs]
    C.word = {};     // stripped word/phrase -> [signs]
    alpha.forEach(function (r) {
      var s = r[0], v = r[1], cell = r[2];
      if (v === '∅') { C.val[s] = ''; C.kind[s] = 'null'; return; }
      C.val[s] = v;
      if (cell.indexOf('alphabet') === 0) {
        C.kind[s] = 'letter'; (C.letter[v] = C.letter[v] || []).push(s);
      } else {
        C.kind[s] = 'syllable'; (C.syl[v] = C.syl[v] || []).push(s);
      }
    });
    nomen.forEach(function (r) {
      var s = r[0], v = r[1];
      C.val[s] = v; C.kind[s] = 'word';
      var k = strip(v).replace(/[^a-z ]/g, '').trim();
      (C.word[k] = C.word[k] || []).push(s);
    });
    C.maxPhrase = 1;
    Object.keys(C.word).forEach(function (k) { C.maxPhrase = Math.max(C.maxPhrase, k.split(' ').length); });
  };

  function pick(arr, rnd) { return arr[rnd ? Math.floor(Math.random() * arr.length) : 0]; }
  function finalVowel(w, v) { return VOW.indexOf(w.slice(-1)) >= 0 ? w.slice(0, -1) + v : w + v; }

  // value of one transcription token
  C.decodeToken = function (t) {
    if (/\^I$/.test(t)) return { v: '', kind: 'null', note: 'cancelled by raised I' };
    if (C.val.hasOwnProperty(t)) return { v: C.val[t], kind: C.kind[t] };
    var m = /^(.+?)([\^<%])$/.exec(t);
    if (m && C.val.hasOwnProperty(m[1])) {
      var fv = { '^': 'e', '<': 'a', '%': 'o' }[m[2]];
      return { v: finalVowel(C.val[m[1]].toLowerCase(), fv), kind: C.kind[m[1]], note: fv + '-final' };
    }
    return { v: null, kind: 'unknown' };
  };

  // decode a token string; '|' or '/' between tokens = word break in the output
  C.decode = function (text) {
    var out = [];
    text.replace(/\|/g, ' / ').split(/\s+/).filter(Boolean).forEach(function (t) {
      if (t === '/') { out.push(' '); return; }
      var d = C.decodeToken(t);
      if (d.v === null) out.push('[' + t + ']');
      else out.push(d.kind === 'word' ? d.v.toLowerCase() : d.v);
    });
    return out.join('').replace(/ +/g, ' ').trim();
  };

  // encipher one stretch of letters with syllables and single letters
  function spell(w, rnd) {
    var toks = [], i = 0;
    while (i < w.length) {
      var done = false;
      for (var n = 3; n >= 2 && !done; n--) {
        var s = w.substr(i, n);
        if (s.length === n && C.syl[s]) { toks.push(pick(C.syl[s], rnd)); i += n; done = true; }
      }
      if (done) continue;
      var c = w[i];
      if (c === 'ñ') c = 'n';
      if (c === 'v') c = 'u';
      if (c === 'k') c = 'c';
      if (C.letter[c]) toks.push(pick(C.letter[c], rnd));
      else toks.push('[' + c + ']');
      i++;
    }
    return toks;
  }

  // encipher one word: whole nomenclator word, word with a final-vowel operator,
  // plural of a nomenclator word, nomenclator stem + spelled ending, or spelled out
  function encWord(w, rnd) {
    if (w === 'que') return [pick(['68', '69', '70'], rnd)];
    if (w === 'y' || w === 'e') return [pick(['13', '15'], rnd)];
    if (w === 'de') return [pick(['ne', '71', '72'], rnd)];
    if (C.word[w]) return [pick(C.word[w], rnd)];
    var ops = { a: '<', e: '^', o: '%' };
    if (w.length > 3 && ops[w.slice(-1)]) {
      for (var j = 0; j < 5; j++) {
        var cand = w.slice(0, -1) + VOW[j];
        if (C.word[cand]) return [pick(C.word[cand], rnd) + ops[w.slice(-1)]];
      }
    }
    // longest nomenclator prefix of 4+ letters, rest spelled (galeras = 186 d, ordenando = 243 v Z no)
    for (var L = w.length - 1; L >= 4; L--) {
      var head = w.slice(0, L);
      if (C.word[head]) return [pick(C.word[head], rnd)].concat(spell(w.slice(L), rnd));
      if (ops[head.slice(-1)]) {
        for (var k = 0; k < 5; k++) {
          var c2 = head.slice(0, -1) + VOW[k];
          if (C.word[c2]) return [pick(C.word[c2], rnd) + ops[head.slice(-1)]].concat(spell(w.slice(L), rnd));
        }
      }
    }
    return spell(w, rnd);
  }

  // encipher plain text; returns array of word-groups (arrays of tokens)
  C.encode = function (text, rnd) {
    var words = strip(text).replace(/[^a-zñ ]+/g, ' ').split(/\s+/).filter(Boolean);
    var out = [], i = 0;
    while (i < words.length) {
      var hit = false;
      for (var n = Math.min(C.maxPhrase, words.length - i); n >= 2 && !hit; n--) {
        var ph = words.slice(i, i + n).join(' ');
        if (C.word[ph]) { out.push({ w: ph, t: [pick(C.word[ph], rnd)] }); i += n; hit = true; }
      }
      if (hit) continue;
      out.push({ w: words[i], t: encWord(words[i], rnd) });
      i++;
    }
    return out;
  };

  root.Cipher1635 = C;
})(typeof window !== 'undefined' ? window : globalThis);
