// Workbench for the Chaos Strikes Back scroll report: encoder/decoder for every tested family,
// a trigram English-likeness meter, a small brute-forcer and an exact-anagram checker.
(function () {
  const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const $ = (id) => document.getElementById(id);

  // ---------- chart tooltips ----------
  const tip = $('tip');
  document.addEventListener('mouseover', (e) => {
    const t = e.target.closest('[data-tip]');
    if (!t) { tip.style.display = 'none'; return; }
    tip.textContent = t.getAttribute('data-tip'); tip.style.display = 'block';
  });
  document.addEventListener('mousemove', (e) => {
    if (tip.style.display === 'block') {
      const x = Math.min(e.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
      tip.style.left = x + 'px'; tip.style.top = (e.clientY + 16) + 'px';
    }
  });

  // ---------- language model ----------
  const raw = atob(MODEL.lm); const LM = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) LM[i] = raw.charCodeAt(i);
  function score(words) {
    const a = [0, 0];
    for (const w of words) { for (const c of w) a.push(c.charCodeAt(0) - 64); a.push(0); }
    let s = 0, n = 0;
    for (let i = 0; i + 2 < a.length; i++) { s -= LM[(a[i] * 27 + a[i + 1]) * 27 + a[i + 2]] / 20; n++; }
    return n ? s / n : -9;
  }

  // ---------- helpers ----------
  const mod = (x, m) => ((x % m) + m) % m;
  const tokens = (t) => t.toUpperCase().split(/[^A-Z]+/).filter(Boolean);
  const lens = (ws) => ws.map((w) => w.length);
  function resplit(s, L) { const out = []; let i = 0; for (const l of L) { out.push(s.slice(i, i + l)); i += l; } return out; }
  const mapWords = (ws, f) => ws.map((w) => [...w].map(f).join(''));
  function inv(p) { const q = new Array(p.length); p.forEach((v, i) => { q[v] = i; }); return q; }
  const applyPerm = (s, p) => p.map((i) => s[i]).join('');   // out[k] = s[p[k]]

  // keyboard layouts
  const KB = {
    qwerty: ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM'], dvorak: ["',.PYFGCRL", 'AOEUIDHTNS', ';QJKXBMWVZ'],
    azerty: ['AZERTYUIOP', 'QSDFGHJKLM', 'WXCVBN'], qwertz: ['QWERTZUIOP', 'ASDFGHJKL', 'YXCVBNM'],
    colemak: ['QWFPGJLUY', 'ARSTDHNEIO', 'ZXCVBKM'] };
  function kbmap(src, dst) { const m = {}; KB[src].forEach((r, i) => [...r].forEach((c, j) => { const d = (KB[dst][i] || '')[j]; if (A.includes(c) && d && A.includes(d)) m[c] = d; })); return m; }

  // rail fence / columnar / route permutations (encryption order: ct[k] = pt[P[k]])
  function railPerm(n, r, off) {
    const cyc = 2 * (r - 1), rail = [];
    for (let i = 0; i < n; i++) { const p = (i + off) % cyc; rail.push(p < r ? p : cyc - p); }
    return [...Array(n).keys()].sort((a, b) => rail[a] - rail[b] || a - b);
  }
  function colPerm(n, key) {
    const w = key.length, order = [...Array(w).keys()].sort((a, b) => key[a] - key[b] || a - b), out = [];
    for (const j of order) for (let i = j; i < n; i += w) out.push(i);
    return out;
  }
  function routePerm(rows, cols, kind) {
    const g = []; for (let r = 0; r < rows; r++) { g.push([]); for (let c = 0; c < cols; c++) g[r].push(r * cols + c); }
    const out = [];
    if (kind === 'cols') { for (let c = 0; c < cols; c++) for (let r = 0; r < rows; r++) out.push(g[r][c]); }
    else if (kind === 'rows-boustro') { for (let r = 0; r < rows; r++) { const row = g[r].slice(); if (r % 2) row.reverse(); out.push(...row); } }
    else if (kind === 'cols-boustro') { for (let c = 0; c < cols; c++) { const col = g.map((row) => row[c]); if (c % 2) col.reverse(); out.push(...col); } }
    else if (kind === 'spiral') {
      let t = 0, b = rows - 1, l = 0, rr = cols - 1;
      while (t <= b && l <= rr) {
        for (let c = l; c <= rr; c++) out.push(g[t][c]); t++;
        for (let r = t; r <= b; r++) out.push(g[r][rr]); rr--;
        if (t <= b) { for (let c = rr; c >= l; c--) out.push(g[b][c]); b--; }
        if (l <= rr) { for (let r = b; r >= t; r--) out.push(g[r][l]); l++; }
      }
    } else if (kind === 'diagonals') {
      for (let s = 0; s < rows + cols - 1; s++) for (let r = 0; r < rows; r++) { const c = s - r; if (c >= 0 && c < cols) out.push(g[r][c]); }
    } else { for (let r = 0; r < rows; r++) out.push(...g[r]); }
    return out;
  }

  // ---------- families ----------
  const VOW = { AEIOU: 'AEIOU', AEIOUY: 'AEIOUY' };
  const FAM = {
    caesar: { params: [['k', 'shift', 'number', 3, 0, 25]],
      run: (ws, p, enc) => mapWords(ws, (c) => A[mod(A.indexOf(c) + (enc ? 1 : -1) * p.k, 26)]),
      space: () => [...Array(25).keys()].map((i) => ({ k: i + 1 })) },
    affine: { params: [['a', 'a (odd, not 13)', 'number', 5, 1, 25], ['b', 'b', 'number', 8, 0, 25]],
      run: (ws, p, enc) => {
        const a = +p.a, b = +p.b; let ai = 1; for (let i = 1; i < 26; i++) if ((a * i) % 26 === 1) ai = i;
        return mapWords(ws, (c) => { const x = A.indexOf(c); return A[enc ? mod(a * x + b, 26) : mod(ai * (x - b), 26)]; });
      },
      space: () => { const o = []; for (const a of [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]) for (let b = 0; b < 26; b++) if (a !== 1 || b) o.push({ a, b }); return o; } },
    atbash: { params: [], run: (ws) => mapWords(ws, (c) => A[25 - A.indexOf(c)]), space: () => [{}] },
    revw: { params: [], run: (ws) => ws.map((w) => [...w].reverse().join('')), space: () => [{}] },
    reva: { params: [], run: (ws) => ws.slice().reverse().map((w) => [...w].reverse().join('')), space: () => [{}] },
    vc: { params: [['set', 'vowels', 'select', 'AEIOU', ['AEIOU', 'AEIOUY']], ['i', 'vowel shift', 'number', 1, 0, 5], ['j', 'consonant shift', 'number', 1, 0, 20]],
      run: (ws, p, enc) => {
        const v = VOW[p.set], cons = [...A].filter((c) => !v.includes(c)), s = enc ? 1 : -1;
        return mapWords(ws, (c) => v.includes(c) ? v[mod(v.indexOf(c) + s * p.i, v.length)] : cons[mod(cons.indexOf(c) + s * p.j, cons.length)]);
      },
      space: () => { const o = []; for (const set of ['AEIOU', 'AEIOUY']) for (let i = 0; i < set.length; i++) for (let j = 0; j < 26 - set.length; j++) if (i || j) o.push({ set, i, j }); return o; } },
    kb: { params: [['src', 'typed on', 'select', 'qwerty', Object.keys(KB)], ['dst', 'read as', 'select', 'dvorak', Object.keys(KB)]],
      run: (ws, p, enc) => { const m = enc ? kbmap(p.dst, p.src) : kbmap(p.src, p.dst); return mapWords(ws, (c) => m[c] || c); },
      space: () => { const o = []; for (const s of Object.keys(KB)) for (const d of Object.keys(KB)) if (s !== d) o.push({ src: s, dst: d }); return o; } },
    vig: { params: [['key', 'key', 'text', 'GOR'], ['mode', 'mode', 'select', 'vigenere', ['vigenere', 'beaufort', 'variant']], ['pw', 'restart key each word', 'check', false]],
      run: (ws, p, enc) => {
        const k = tokens(p.key).join('') || 'A'; let i = 0;
        return ws.map((w) => { if (p.pw) i = 0; return [...w].map((c) => {
          const x = A.indexOf(c), s = A.indexOf(k[i++ % k.length]);
          if (p.mode === 'beaufort') return A[mod(s - x, 26)];
          const sign = (p.mode === 'vigenere') !== !!enc ? -1 : 1; return A[mod(x + sign * s, 26)];
        }).join(''); });
      } },
    auto: { params: [['key', 'primer', 'text', 'GOR'], ['mode', 'mode', 'select', 'vigenere', ['vigenere', 'beaufort']]],
      run: (ws, p, enc) => {
        const k = [...(tokens(p.key).join('') || 'A')].map((c) => A.indexOf(c)), ct = [...ws.join('')].map((c) => A.indexOf(c)), out = [];
        for (let i = 0; i < ct.length; i++) {
          if (enc) { const s = i < k.length ? k[i] : ct[i - k.length]; out.push(p.mode === 'beaufort' ? mod(s - ct[i], 26) : mod(ct[i] + s, 26)); }
          else { const s = i < k.length ? k[i] : out[i - k.length]; out.push(p.mode === 'beaufort' ? mod(s - ct[i], 26) : mod(ct[i] - s, 26)); }
        }
        return resplit(out.map((x) => A[x]).join(''), lens(ws));
      } },
    run: { params: [['src', 'source', 'select', 'Gor coin motto', Object.keys(RUNTEXTS)], ['off', 'offset', 'number', 0, 0, 2000], ['mode', 'mode', 'select', 'vigenere', ['vigenere', 'beaufort', 'variant']]],
      run: (ws, p, enc) => {
        let src = RUNTEXTS[p.src]; while (src.length < 200) src += src;
        let i = +p.off;
        return ws.map((w) => [...w].map((c) => {
          const x = A.indexOf(c), s = A.indexOf(src[i++ % src.length]);
          if (p.mode === 'beaufort') return A[mod(s - x, 26)];
          const sign = (p.mode === 'vigenere') !== !!enc ? -1 : 1; return A[mod(x + sign * s, 26)];
        }).join(''));
      },
      space: (ws) => { const o = []; for (const src of Object.keys(RUNTEXTS)) for (const mode of ['vigenere', 'beaufort', 'variant']) for (let off = 0; off < Math.min(RUNTEXTS[src].length, 1500); off++) o.push({ src, off, mode }); return o; } },
    rail: { params: [['r', 'rails', 'number', 3, 2, 30], ['off', 'offset', 'number', 0, 0, 58]],
      run: (ws, p, enc) => { const s = ws.join(''), P = railPerm(s.length, +p.r, +p.off % (2 * (+p.r - 1))); return resplit(applyPerm(s, enc ? P : inv(P)), lens(ws)); },
      space: (ws) => { const o = []; for (let r = 2; r <= 20; r++) for (let off = 0; off < 2 * (r - 1); off++) o.push({ r, off }); return o; } },
    col: { params: [['key', 'key (word or digits)', 'text', '3142']],
      run: (ws, p, enc) => {
        const k = /^\d+$/.test(p.key) ? [...p.key].map(Number) : [...tokens(p.key).join('')].map((c) => A.indexOf(c));
        if (!k.length) return ws; const s = ws.join(''), P = colPerm(s.length, k); return resplit(applyPerm(s, enc ? P : inv(P)), lens(ws));
      },
      space: () => { const o = []; const perms = (n) => { const r = []; const go = (a, rest) => { if (!rest.length) r.push(a); rest.forEach((x, i) => go(a.concat(x), rest.filter((_, j) => j !== i))); }; go([], [...Array(n).keys()]); return r; };
        for (let w = 2; w <= 6; w++) for (const p of perms(w)) o.push({ key: p.join('') }); return o; } },
    route: { params: [['dims', 'grid', 'select', '7x8', ['2x28', '4x14', '7x8', '8x7', '14x4', '28x2']], ['kind', 'route', 'select', 'spiral', ['cols', 'rows-boustro', 'cols-boustro', 'spiral', 'diagonals']], ['rev', 'read backwards', 'check', false]],
      run: (ws, p, enc) => {
        const s = ws.join(''), [r, c] = p.dims.split('x').map(Number);
        if (r * c !== s.length) return ws;
        let P = routePerm(r, c, p.kind); if (p.rev) P = P.slice().reverse();
        return resplit(applyPerm(s, enc ? P : inv(P)), lens(ws));
      },
      space: () => { const o = []; for (const dims of ['2x28', '4x14', '7x8', '8x7', '14x4', '28x2']) for (const kind of ['cols', 'rows-boustro', 'cols-boustro', 'spiral', 'diagonals']) for (const rev of [false, true]) o.push({ dims, kind, rev }); return o; } },
  };

  // ---------- UI ----------
  const fam = $('fam'), params = $('params'), out = $('wbout'), inp = $('wbin');
  function buildParams() {
    params.innerHTML = '';
    for (const [id, label, type, def, a, b] of FAM[fam.value].params) {
      const wrap = document.createElement('span'); const lab = document.createElement('label'); lab.textContent = label; lab.htmlFor = 'p_' + id;
      let el;
      if (type === 'select') { el = document.createElement('select'); for (const o of a) { const op = document.createElement('option'); op.value = op.textContent = o; el.appendChild(op); } el.value = def; }
      else if (type === 'check') { el = document.createElement('input'); el.type = 'checkbox'; el.checked = def; }
      else { el = document.createElement('input'); el.type = type; el.value = def; if (type === 'number') { el.min = a; el.max = b; el.style.width = '5em'; } else el.style.width = '12em'; }
      el.id = 'p_' + id; el.addEventListener('input', render); el.addEventListener('change', render);
      wrap.appendChild(lab); wrap.appendChild(el); params.appendChild(wrap);
    }
  }
  function getParams() {
    const p = {};
    for (const [id, , type] of FAM[fam.value].params) { const el = $('p_' + id); p[id] = type === 'check' ? el.checked : (type === 'number' ? +el.value : el.value); }
    return p;
  }
  const enc = () => document.querySelector('input[name=dir]:checked').value === 'enc';
  function showWords(ws) {
    out.innerHTML = '';
    ws.forEach((w, i) => {
      const s = document.createElement('span'); s.textContent = w;
      if (DICT.has(w) && (w.length > 1 || 'AIO'.includes(w))) s.className = 'dw';
      out.appendChild(s); if (i < ws.length - 1) out.appendChild(document.createTextNode(' '));
    });
  }
  // meter
  const LO = -4.6, HI = -1.6, pos = (v) => Math.max(0, Math.min(100, (v - LO) / (HI - LO) * 100));
  function buildMeter() {
    const m = $('meter');
    for (const [k, name] of [['cipher', 'cipher-like'], ['scroll', 'scroll'], ['gibberish', 'gibberish'], ['english', 'English']]) {
      const d = document.createElement('div'); d.className = 'ref'; d.style.left = pos(MODEL.ref[k]) + '%';
      d.innerHTML = '<span>' + name + '</span>'; m.appendChild(d);
    }
  }
  function render() {
    const ws = tokens(inp.value); if (!ws.length) { out.textContent = ''; return; }
    const r = FAM[fam.value].run(ws, getParams(), enc());
    showWords(r);
    const sc = score(r); $('mfill').style.width = pos(sc) + '%';
    $('mval').textContent = 'English-likeness ' + sc.toFixed(2) + ' per char (English ≈ ' + MODEL.ref.english.toFixed(2) + ', scroll as written ' + MODEL.ref.scroll.toFixed(2) + ')';
  }
  function brute() {
    const f = FAM[fam.value]; const ws = tokens(inp.value); const bo = $('bfout');
    if (!f.space) { bo.textContent = 'This family has an open-ended key; the report tested 58k dictionary words + game terms (section 3).'; return; }
    const res = [];
    for (const p of f.space(ws)) { const r = f.run(ws, p, false); res.push([score(r), r.join(' '), p]); }
    res.sort((a, b) => b[0] - a[0]);
    bo.innerHTML = '<p class="small">' + res.length + ' keys tried (decrypt direction). Best:</p>' +
      res.slice(0, 8).map((x) => '<div>' + x[0].toFixed(2) + '  ' + x[1] + '  <span class="small">' + JSON.stringify(x[2]) + '</span></div>').join('');
  }
  fam.addEventListener('change', () => { buildParams(); render(); $('bfout').innerHTML = ''; });
  inp.addEventListener('input', render);
  document.querySelectorAll('input[name=dir]').forEach((e) => e.addEventListener('change', render));
  $('wbreset').addEventListener('click', () => { inp.value = SCROLL; render(); });
  $('bf').addEventListener('click', brute);
  buildParams(); buildMeter(); render();

  // ---------- anagram checker ----------
  const BASE = {}; for (const c of SCROLL.replace(/ /g, '')) BASE[c] = (BASE[c] || 0) + 1;
  function checkAnagram() {
    const t = $('anin').value.toUpperCase().replace(/[^A-Z]/g, ''), C = {};
    for (const c of t) C[c] = (C[c] || 0) + 1;
    const missing = [], extra = [];
    for (const c of A) { const d = (C[c] || 0) - (BASE[c] || 0); if (d < 0) missing.push(c + '×' + (-d)); if (d > 0) extra.push(c + '×' + d); }
    const ok = !missing.length && !extra.length;
    $('anres').innerHTML = ok ? '<span class="ok">Exact anagram of the scroll (all 56 letters used once).</span>'
      : '<span class="bad">Not exact.</span> <span>' + t.length + '/56 letters.' + (missing.length ? ' Unused: ' + missing.join(' ') + '.' : '') + (extra.length ? ' Too many: ' + extra.join(' ') + '.' : '') + '</span>';
    const pool = $('anpool'); pool.innerHTML = '';
    for (const c of A) { if (!BASE[c] && !C[c]) continue; const s = document.createElement('span'); const used = C[c] || 0, have = BASE[c] || 0;
      s.textContent = c + ' ' + used + '/' + have; s.className = used === have ? 'done' : (used > have ? 'miss' : ''); pool.appendChild(s); }
  }
  $('anin').addEventListener('input', checkAnagram); checkAnagram();
})();
