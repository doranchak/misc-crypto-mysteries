// page logic for index.html (spoilers, visualizer, en/decoder, phase-1 histogram). DATA is injected by build_report.py.
// Spoiler blocks (.spoiler[data-kind]) hold their HTML base64-encoded in data-payload; DATA.secret holds the key and the
// histogram (which marks the true configuration). Nothing of either is put on the page until the reader confirms.
const unb64 = s => new TextDecoder().decode(Uint8Array.from(atob(s), c => c.charCodeAt(0)));
const SECRET = DATA.secret ? JSON.parse(unb64(DATA.secret)) : {};

// ---------------- spoilers ----------------
const SPOIL = (function () {
  const open = {}, hooks = { solution: [], method: [] };
  const MSG = {
    solution: ['Show the solution?', 'This shows the recovered key, the decrypted plaintext and the answer, in every solution section of this page. ' +
      'If you want to solve the challenge yourself, press Cancel.', 'Show the solution'],
    method: ['Show the method?', 'This shows how the key was found: the attack and the programs that ran it. It does not show the key or the plaintext. ' +
      'If you want to work out an attack yourself, press Cancel.', 'Show the method']
  };
  function ask(kind) {
    const [title, text, ok] = MSG[kind];
    const dlg = document.getElementById('spdlg');
    if (!dlg || typeof dlg.showModal !== 'function') return Promise.resolve(window.confirm(title + '\n\n' + text));
    dlg.querySelector('h3').textContent = title;
    dlg.querySelector('p').textContent = text;
    dlg.querySelector('.sp-ok').textContent = ok;
    dlg.returnValue = '';
    return new Promise(res => {
      // submit (a button) and cancel (Esc) fire at once; close is queued, so it is only the fallback
      const ac = new AbortController(), opt = { signal: ac.signal };
      const done = v => { ac.abort(); res(v); };
      dlg.querySelector('form').addEventListener('submit', e => { if (e.submitter) done(e.submitter.value === 'ok'); }, opt);
      dlg.addEventListener('cancel', () => done(false), opt);
      dlg.addEventListener('close', () => done(dlg.returnValue === 'ok'), opt);
      dlg.showModal();
      dlg.querySelector('.sp-cancel').focus();
    });
  }
  function reveal(kind) {
    open[kind] = true;
    document.querySelectorAll('.spoiler[data-kind="' + kind + '"]').forEach(el => {
      const body = document.createElement('div');
      body.className = 'sp-body';
      body.innerHTML = unb64(el.dataset.payload);
      el.replaceChildren(body);
      el.classList.add('open');
    });
    hooks[kind].forEach(f => f());
  }
  // Ask, then open every block of this kind. anchor (an element) is kept at the same place on screen,
  // so that blocks opening above it do not push it away.
  async function request(kind, anchor) {
    if (open[kind]) return true;
    if (!await ask(kind)) return false;
    const y = anchor ? anchor.getBoundingClientRect().top : 0;
    reveal(kind);
    if (anchor && anchor.isConnected) window.scrollBy(0, anchor.getBoundingClientRect().top - y);
    return true;
  }
  document.querySelectorAll('.spoiler .sp-btn').forEach(b => {
    const el = b.closest('.spoiler');
    b.addEventListener('click', () => request(el.dataset.kind, el));
  });
  return { request, on: (kind, f) => hooks[kind].push(f), isOpen: kind => !!open[kind] };
})();

(function () {
  const $ = id => document.getElementById(id);
  const L = n => String.fromCharCode(65 + n);
  const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

  // ---------------- visualizer (inside a solution spoiler) ----------------
  SPOIL.on('solution', function initViz() {
  const V = DATA.viz;
  if (V && SECRET.key && $('strip')) {
    const R = SIGABA.run(SECRET.key, V.ct, true, 889);
    const K = R.key;
    const strip = $('strip');
    R.trace.forEach((st, t) => {
      const d = document.createElement('span');
      d.className = 'lc' + (t < V.known ? ' kn' : '');
      d.title = 'letter ' + (t + 1) + ': cipher ' + L(st.in) + ' -> plain ' + L(st.out);
      d.innerHTML = '<i>' + L(st.out) + '</i><u>' + L(st.in) + '</u>';
      d.onclick = () => show(t);
      strip.appendChild(d);
    });
    const cells = strip.children;
    const slider = $('vslider'); slider.max = R.trace.length - 1;
    let cur = 0, timer = null;
    function rotBox(lbl, pos, cls, note) {
      return '<div class="rot ' + cls + '"><span>' + lbl + '</span><b>' + pos + '</b><span>' + (note || '&nbsp;') + '</span></div>';
    }
    function show(t) {
      cur = t; slider.value = t;
      for (const c of cells) c.classList.remove('sel');
      cells[t].classList.add('sel');
      const st = R.trace[t];
      // cipher bank
      let h = '';
      for (let i = 0; i < 5; i++) {
        const stp = st.mask >> i & 1;
        h += rotBox('slot ' + (i + 1) + ' · ' + K.cr[i] + (K.crev[i] ? 'R' : 'N'), L(st.cp[i]), stp ? 'step' : '', stp ? 'steps' : 'stays');
      }
      $('bankC').innerHTML = '<div class="bl">Cipher bank</div>' + h;
      // control bank: fast = slot 3, medium = slot 4, slow = slot 2 (1-based)
      const mv = [false, st.kp[2] === 14 && st.kp[3] === 14, true, st.kp[2] === 14, false];
      const role = ['fixed', 'slow', 'fast', 'medium', 'fixed'];
      h = '';
      for (let i = 0; i < 5; i++) h += rotBox('slot ' + (i + 1) + ' · ' + K.kr[i] + (K.krev[i] ? 'R' : 'N'), L(st.kp[i]), mv[i] ? 'mv' : '', role[i] + (mv[i] ? ' · moves' : ''));
      $('bankK').innerHTML = '<div class="bl">Control bank</div>' + h;
      h = '';
      for (let i = 0; i < 5; i++) h += rotBox('slot ' + (i + 1) + ' · ' + K.ir[i], K.ip[i], '', 'fixed');
      $('bankI').innerHTML = '<div class="bl">Index bank</div>' + h;
      // paths
      let p = 'Letter ' + (t + 1) + ' of ' + R.trace.length + (t < V.known ? ' (known plaintext)' : ' (recovered)') + '\n';
      p += 'Decrypt, right to left: ' + st.cpath.map(L).join(' → ') + '   (cipher ' + L(st.in) + ' → plain ' + L(st.out) + ')\n';
      p += 'Control currents (enter control slot 5, leave slot 1) → index input → index output → magnet:\n';
      for (const a of st.active) {
        p += '  ' + L(a.in) + ': ' + a.path.map(L).join('→') + '  → in ' + a.idxIn + ' → out ' + a.idxOut + ' → magnet ' + (a.magnet + 1) + '\n';
      }
      const steps = []; for (let i = 0; i < 5; i++) if (st.mask >> i & 1) steps.push(i + 1);
      p += 'After this letter cipher slots ' + steps.join(', ') + ' step (' + steps.length + ' of 5).';
      $('vpaths').textContent = p;
    }
    slider.oninput = () => show(+slider.value);
    $('vprev').onclick = () => show(Math.max(0, cur - 1));
    $('vnext').onclick = () => show(Math.min(R.trace.length - 1, cur + 1));
    $('vfirst').onclick = () => show(0);
    $('vnew').onclick = () => show(Math.min(R.trace.length - 1, V.known));
    $('vplay').onclick = () => {
      if (timer) { clearInterval(timer); timer = null; $('vplay').classList.remove('on'); $('vplay').textContent = 'Play'; return; }
      $('vplay').classList.add('on'); $('vplay').textContent = 'Pause';
      timer = setInterval(() => { if (cur >= R.trace.length - 1) { $('vplay').click(); return; } show(cur + 1); }, 450);
    };
    show(V.known < R.trace.length ? V.known : 0);
  }
  });

  // ---------------- en/decoder ----------------
  if ($('tkey')) {
    $('tkey').value = DATA.tool.key; $('tin').value = DATA.tool.text;
    const go = dec => {
      try {
        const model = +$('tmodel').value;
        let txt = $('tin').value.toUpperCase();
        if (!dec) txt = txt.replace(/ /g, 'Z');
        const r = SIGABA.run($('tkey').value, txt, dec, model);
        let o = r.out;
        if (dec && $('tz').checked) o = o.replace(/Z/g, ' ');
        $('tout').value = o; $('terr').textContent = r.out.length + ' letters';
      } catch (e) { $('terr').textContent = e.message; }
    };
    $('tenc').onclick = () => go(false);
    $('tdec').onclick = () => go(true);
    $('trand').onclick = () => {
      const perm = [...Array(10).keys()].sort(() => Math.random() - .5);
      const ip = [...Array(5).keys()].sort(() => Math.random() - .5);
      let k = perm.map(d => d + (Math.random() < .5 ? 'N' : 'R')).join('') + ip.join('');
      for (let i = 0; i < 10; i++) k += L(Math.floor(Math.random() * 26));
      for (let i = 0; i < 5; i++) k += Math.floor(Math.random() * 10);
      $('tkey').value = k;
    };
    $('tct').onclick = () => { $('tin').value = DATA.tool.ct; $('tmodel').value = '889'; $('tout').value = ''; $('terr').textContent = ''; };
    $('tsol').onclick = async () => {
      if (!SECRET.key || !await SPOIL.request('solution', $('tool'))) return;
      $('tkey').value = SECRET.key; $('tin').value = DATA.tool.ct; $('tmodel').value = '889'; go(true);
    };
  }

  // ---------------- histogram (inside a solution spoiler: it marks the true configuration) ----------------
  SPOIL.on('solution', function initHist() {
  const H = SECRET.hist;
  if (H && $('hist')) {
    const box = $('hist'), tip = box.querySelector('.tip');
    const W = 1000, Hh = 320, ml = 62, mr = 16, mt = 16, mb = 46;
    const xs = H.edges, n = H.counts.length;
    const x0 = xs[0], x1 = Math.max(xs[n], H.mark ? H.mark.x + 2 : xs[n]);
    const X = v => ml + (v - x0) / (x1 - x0) * (W - ml - mr);
    const ymax = Math.log10(Math.max(...H.counts) * 1.5);
    const Y = c => c <= 0 ? Hh - mb : Hh - mb - Math.log10(c + 1) / ymax * (Hh - mt - mb);
    let s = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" role="img" aria-label="' + esc(H.aria) + '">';
    for (let e = 0; e <= Math.floor(ymax); e++) {
      const y = Y(Math.pow(10, e) - 1);
      s += '<line class="ax" x1="' + ml + '" x2="' + (W - mr) + '" y1="' + y + '" y2="' + y + '" stroke-dasharray="' + (e ? '2 4' : '') + '"/>';
      s += '<text class="axt" x="' + (ml - 8) + '" y="' + (y + 4) + '" text-anchor="end">' + (e === 0 ? '1' : '10' + (e === 1 ? '' : '<tspan dy="-6" font-size="9">' + e + '</tspan>')) + '</text>';
    }
    const step = H.tick;
    for (let v = Math.ceil(x0 / step) * step; v <= x1; v += step) {
      s += '<text class="axt" x="' + X(v) + '" y="' + (Hh - mb + 18) + '" text-anchor="middle">' + v + '</text>';
    }
    s += '<text class="axt" x="' + ((ml + W - mr) / 2) + '" y="' + (Hh - 6) + '" text-anchor="middle">' + esc(H.xlabel) + '</text>';
    s += '<text class="axt" transform="translate(14,' + ((mt + Hh - mb) / 2) + ') rotate(-90)" text-anchor="middle">' + esc(H.ylabel) + '</text>';
    for (let i = 0; i < n; i++) {
      if (!H.counts[i]) continue;
      const xa = X(xs[i]) + 1, xb = X(xs[i + 1]) - 1, y = Y(H.counts[i]), y0 = Hh - mb;
      const w = Math.max(1, xb - xa), r = Math.min(3, w / 2, (y0 - y) / 2);
      s += '<path class="bar" data-i="' + i + '" d="M' + xa + ',' + y0 + 'V' + (y + r) + 'Q' + xa + ',' + y + ' ' + (xa + r) + ',' + y + 'H' + (xa + w - r) + 'Q' + (xa + w) + ',' + y + ' ' + (xa + w) + ',' + (y + r) + 'V' + y0 + 'Z"/>';
    }
    if (H.mark) {
      const mx = X(H.mark.x);
      s += '<line class="gm" x1="' + mx + '" x2="' + mx + '" y1="' + mt + '" y2="' + (Hh - mb) + '"/>';
      s += '<text class="gmt" x="' + (mx - 6) + '" y="' + (mt + 12) + '" text-anchor="end">' + esc(H.mark.label) + '</text>';
    }
    s += '</svg>';
    box.insertAdjacentHTML('afterbegin', s);
    box.querySelectorAll('.bar').forEach(b => {
      b.addEventListener('mousemove', ev => {
        const i = +b.dataset.i, r = box.getBoundingClientRect();
        tip.style.display = 'block';
        tip.innerHTML = H.xlabel + ' ' + xs[i].toFixed(1) + '–' + xs[i + 1].toFixed(1) + ': <b>' + H.counts[i].toLocaleString() + '</b> configurations';
        tip.style.left = Math.min(ev.clientX - r.left + 12, r.width - 260) + 'px'; tip.style.top = (ev.clientY - r.top - 34) + 'px';
      });
      b.addEventListener('mouseleave', () => tip.style.display = 'none');
    });
  }
  });
})();
// ---------------- live self-test ----------------
(function () {
  const el = document.getElementById('selftest'); if (!el) return;
  const out = [];
  const tv = SIGABA.run('0R1N2N3N4R5N6N7R8N9N01234ABCDEFGHIJ01234', 'AAAAAAAAAAAAAAAAAAAA', false, 889).out;
  out.push((tv === 'JTSCALXDRWOQKRXHKMVD' ? 'PASS' : 'FAIL') + '  README test vector (CSP-889, 20 × A) → ' + tv);
  const back = SIGABA.run('0R1N2N3N4R5N6N7R8N9N01234ABCDEFGHIJ01234', tv, true, 889).out;
  out.push((back === 'AAAAAAAAAAAAAAAAAAAA' ? 'PASS' : 'FAIL') + '  decrypting it again gives ' + back);
  if (DATA.viz && SECRET.key && DATA.check) {  // uses the key without showing it or the plaintext
    const d = SIGABA.run(SECRET.key, DATA.viz.ct, true, 889).out;
    out.push((d.slice(0, 100) === DATA.check.known ? 'PASS' : 'FAIL') + '  recovered key decrypts letters 1–100 to the known plaintext');
    const re = SIGABA.run(SECRET.key, d, false, 889).out;
    out.push((re === DATA.viz.ct ? 'PASS' : 'FAIL') + '  re-encrypting the 200-letter plaintext gives the challenge ciphertext');
  }
  el.textContent = out.join('\n');
})();
