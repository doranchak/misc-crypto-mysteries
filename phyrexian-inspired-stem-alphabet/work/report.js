(function () {
  const lines = DATA.lines, classes = DATA.classes;
  const CAT = (g) => { const c = classes.find((k) => k.g === g); return c ? 'img/catalog/' + c.safe + '.jpg' : null; };
  let key = Object.assign({}, DATA.best);
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // ---------- key table ----------
  function buildKeytab() {
    $('keytab').innerHTML = classes.map((c) => `<label title="${esc(c.desc)}"><img src="img/glyphs/${c.safe}.jpg" alt=""><span>${esc(c.g)}</span><span class="muted">${c.n}</span><input data-g="${esc(c.g)}" maxlength="1" value="${esc((key[c.g] || '').toUpperCase())}"></label>`).join('');
    $('keytab').querySelectorAll('input').forEach((inp) => inp.addEventListener('input', () => {
      const v = inp.value.replace(/[^a-z,?]/gi, '').slice(-1).toLowerCase();
      inp.value = v.toUpperCase();
      if (v) key[inp.dataset.g] = v; else delete key[inp.dataset.g];
      refresh();
    }));
  }
  $('kBest').onclick = () => { key = Object.assign({}, DATA.best); buildKeytab(); refresh(); };
  $('kClear').onclick = () => { key = {}; buildKeytab(); refresh(); };
  $('kFreq').onclick = () => { key = {}; const f = 'etaoinshrdlcumwfgypbvkjxqz'; classes.forEach((c, i) => { key[c.g] = f[i]; }); buildKeytab(); refresh(); };

  // ---------- visualizer ----------
  function buildViz() {
    const out = [];
    lines.forEach((L) => {
      const boxes = [], toks = [], lets = [];
      L.glyphs.forEach(([g, x], i) => {
        const left = (x - L.x0) / L.w * 100;
        if (g === '.' || g === 'o') { toks.push(`<span class="mark" style="left:${left}%">${g === '.' ? '●' : '○'}</span>`); lets.push(`<span class="mark" style="left:${left}%">${g === '.' ? '.' : ''}</span>`); return; }
        const bw = 50 / L.w * 100;
        boxes.push(`<div class="gbox" data-g="${esc(g)}" data-i="${L.id}.${i}" style="left:${left - bw / 2}%;width:${bw}%"></div>`);
        toks.push(`<span data-g="${esc(g)}" style="left:${left}%">${esc(g)}</span>`);
        lets.push(`<span data-g="${esc(g)}" data-let="1" style="left:${left}%"></span>`);
      });
      out.push(`<div class="vline"><div class="vh">page ${L.page} line ${L.line}</div><div class="stripwrap boxes"><img src="${L.img}" alt="page ${L.page} line ${L.line}" loading="lazy">${boxes.join('')}</div><div class="labrow">${toks.join('')}</div><div class="labrow let">${lets.join('')}</div></div>`);
    });
    $('viz').innerHTML = out.join('');
    const all = () => document.querySelectorAll('#viz [data-g]');
    $('viz').addEventListener('mouseover', (e) => {
      const t = e.target.closest('[data-g]'); if (!t) return;
      const g = t.dataset.g; let n = 0;
      all().forEach((el) => { const on = el.dataset.g === g; el.classList.toggle('hl', on); if (on && el.classList.contains('gbox')) n++; });
      const c = classes.find((k) => k.g === g);
      $('vzInfo').textContent = `${g}  ×${n}  ${c ? c.desc : ''}`;
    });
    $('viz').addEventListener('mouseleave', () => all().forEach((el) => el.classList.remove('hl')));
    $('viz').addEventListener('click', (e) => {
      const t = e.target.closest('[data-g]'); if (!t) return;
      const src = CAT(t.dataset.g); if (!src) return;
      $('catTitle').textContent = 'all instances of ' + t.dataset.g + ' (labels: page+line.index)  [click to close]';
      $('catImg').src = src; $('catpop').style.display = 'block';
    });
    $('catpop').onclick = () => { $('catpop').style.display = 'none'; };
    $('vzLetters').onchange = (e) => document.querySelectorAll('.labrow.let').forEach((r) => { r.style.display = e.target.checked ? '' : 'none'; });
    $('vzBoxes').onchange = (e) => document.querySelectorAll('.stripwrap').forEach((r) => r.classList.toggle('boxes', e.target.checked));
  }

  // ---------- decode / encode ----------
  function refresh() {
    document.querySelectorAll('#viz [data-let]').forEach((el) => { el.textContent = key[el.dataset.g] || '·'; });
    $('decOut').textContent = lines.map((L) => `p${L.page} L${String(L.line).padStart(2)}  ` + L.glyphs.map(([g]) => g === '.' ? '.' : g === 'o' ? '°' : (key[g] || '·')).join('')).join('\n');
    encode();
  }
  function encode() {
    const inv = {};
    classes.forEach((c) => { const l = key[c.g]; if (l && !inv[l]) inv[l] = c; });
    const txt = $('encIn').value.toLowerCase().replace(/j/g, 'i').replace(/[^a-z,]/g, '');
    const cs = txt.split('').map((ch) => inv[ch] || null);
    $('encTok').textContent = cs.map((c) => (c ? c.g : '?')).join(' ');
    $('encImg').style.gridTemplateColumns = `repeat(${Math.min(Math.max(cs.length, 1), 24)}, 30px)`;
    $('encImg').innerHTML = cs.map((c) => (c ? `<div title="${esc(c.g)}"><img src="img/glyphs/${c.safe}.jpg" alt="${esc(c.g)}"></div>` : '<div>?</div>')).join('');
  }
  $('encIn').addEventListener('input', encode);
  buildKeytab(); buildViz(); refresh();
})();
