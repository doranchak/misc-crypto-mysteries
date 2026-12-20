'use strict';
/* ---------- cipher primitives ---------- */
function railPattern(n, r, off) {
  const out = [];
  if (r < 2) { for (let i = 0; i < n; i++) out.push(0); return out; }
  const cyc = 2 * (r - 1);
  for (let i = 0; i < n; i++) { const p = (i + off) % cyc; out.push(p < r ? p : cyc - p); }
  return out;
}
function railOrder(n, r, off) {
  const pat = railPattern(n, r, off);
  const idx = [...Array(n).keys()];
  idx.sort((a, b) => pat[a] - pat[b] || a - b);
  return idx;
}
function railEnc(s, r, off) { const a = Array.from(s); return railOrder(a.length, r, off || 0).map(i => a[i]).join(''); }
function railDec(s, r, off) {
  const a = Array.from(s), ord = railOrder(a.length, r, off || 0), out = new Array(a.length);
  ord.forEach((pos, k) => { out[pos] = a[k]; });
  return out.join('');
}
function shiftCh(ch, k) {
  const c = ch.charCodeAt(0);
  if (c >= 65 && c <= 90) return String.fromCharCode((c - 65 + k % 26 + 26) % 26 + 65);
  if (c >= 97 && c <= 122) return String.fromCharCode((c - 97 + k % 26 + 26) % 26 + 97);
  return ch;
}
function caesar(s, k) { return Array.from(s).map(ch => shiftCh(ch, k)).join(''); }
function atbash(s) {
  return Array.from(s).map(ch => {
    const c = ch.charCodeAt(0);
    if (c >= 65 && c <= 90) return String.fromCharCode(155 - c);
    if (c >= 97 && c <= 122) return String.fromCharCode(219 - c);
    return ch;
  }).join('');
}
function isLetter(ch) { return /^[A-Za-z]$/.test(ch); }
/* Vigenere family over several lines; key advances on letters only. phases: optional explicit start index per line. dir=+1 decrypt, -1 encrypt */
function vigLines(lines, key, shift, mode, phases, dir) {
  const K = Array.from(key.toUpperCase()).filter(isLetter).map(ch => (ch.charCodeAt(0) - 65 + shift) % 26);
  let pos = 0;
  return lines.map((line, li) => {
    if (phases && phases[li] !== undefined) pos = phases[li];
    return Array.from(line).map(ch => {
      if (!isLetter(ch)) return ch;
      const up = ch === ch.toUpperCase(), x = ch.toUpperCase().charCodeAt(0) - 65, k = K[pos % K.length];
      pos++;
      let p;
      if (mode === 'beau') p = (k - x + 26) % 26;                       // self-inverse
      else if (mode === 'var') p = dir > 0 ? (x + k) % 26 : (x - k + 26) % 26;
      else p = dir > 0 ? (x - k + 26) % 26 : (x + k) % 26;
      const o = String.fromCharCode(65 + p);
      return up ? o : o.toLowerCase();
    }).join('');
  });
}
function hexDecode(lines) {
  const bytes = [];
  lines.forEach(l => {
    const t = l.trim().split(/\s+/).filter(x => x);
    if (!t.length) return;
    t.forEach(x => bytes.push(parseInt(x, 16)));
    if (t[t.length - 1].toUpperCase() !== '0A') bytes.push(10);   // a display line break stands for a newline
  });
  return String.fromCharCode(...bytes).split('\n').filter(x => x.length);
}
function hexEncode(lines) {
  return [('\n' + lines.join('\n') + '\n').split('').map(ch => ch.charCodeAt(0).toString(16).toUpperCase().padStart(2, '0')).join(' ')];
}

/* ---------- step pipeline ---------- */
function parseSteps(text) {
  return text.split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#')).map(l => {
    const a = l.split(/\s+/), op = a[0].toLowerCase();
    if (op === 'rail') return { op, r: a[1].split(',').map(Number), off: Number(a[2] || 0) };
    if (op === 'caesar') return { op, k: Number(a[1]), only: a[2] ? a[2].split(',').map(Number) : null };
    if (op === 'atbash') return { op, only: a[1] ? a[1].split(',').map(Number) : null };
    if (op === 'vig') return { op, key: a[1], shift: Number(a[2] || 0), mode: a[3] || 'vig', phases: a[4] ? a[4].split(',').map(Number) : null };
    if (['wordrev', 'reverse', 'hex'].includes(op)) return { op };
    throw new Error('unknown step: ' + l);
  });
}
function applyStep(st, lines, dir) {
  const sel = (i) => !st.only || st.only.includes(i + 1);
  switch (st.op) {
    case 'rail': return lines.map((l, i) => { const r = st.r[Math.min(i, st.r.length - 1)]; return dir > 0 ? railDec(l, r, st.off) : railEnc(l, r, st.off); });
    case 'caesar': return lines.map((l, i) => sel(i) ? caesar(l, dir > 0 ? st.k : -st.k) : l);
    case 'atbash': return lines.map((l, i) => sel(i) ? atbash(l) : l);
    case 'vig': return vigLines(lines, st.key, st.shift, st.mode, st.phases, dir);
    case 'wordrev': return lines.map(l => l.split(' ').map(w => Array.from(w).reverse().join('')).join(' '));
    case 'reverse': return lines.map(l => Array.from(l).reverse().join(''));
    case 'hex': return dir > 0 ? hexDecode(lines) : hexEncode(lines);
  }
}
function decode(ct, stepsText) { let L = ct.split('\n'); for (const st of parseSteps(stepsText)) L = applyStep(st, L, 1); return L.join('\n'); }
function encode(pt, stepsText) { let L = pt.split('\n'); for (const st of parseSteps(stepsText).reverse()) L = applyStep(st, L, -1); return L.join('\n'); }

/* ---------- presets (ciphertexts as in the images) ---------- */
const PRESETS = [
  { id: '42', name: '#42 Vigenère SIXTYFOUR+9 (new)', steps: 'vig SIXTYFOUR 9',
    ct: 'uyka jcioievj ca bfjhu\nnnkas jruokgku ck iisv\nyvlsi uaje gpk uidst wui\nh holbf uouwzxfee rtf scpw\nwif ou ac yoanv',
    pt: 'they collided at night\nwhite mountain on fire\nsteel rain and glass fog\na tribe displaced and lost\nwho is to blame' },
  { id: '4', name: '#4 Vigenère SIXTYFOUR, Italian (new; corrected letters, key slip before QFFA)', steps: 'vig SIXTYFOUR 0 vig 0,57,75',
    ct: 'MV ZHLYOXZFW ZAC LZC UAMAX SS ULRFLB KC ZQWZVM, IT QUOXR. UPF AY RSMJG QI\nLYSUOV KCIEY XIU KWAQT.\nQFFA MLS DBWMAO PVVWST YI SHKJIJUG',
    pt: 'UN CONTADINO CHE GLI DIEDE UN GRANDE RE UCCIDE, LA SPADA. CHI HA MESSO IL\nSANGUE SULLA SUA TESTA.\nXHAM SUA VEDOVA VEDOVA AD ENTRAMBI',
    note: 'Phases 0, 57, 75: the third segment should start at key position 76 but starts at 75 (the slip). The word XHAM is unread.' },
  { id: '12', name: '#12 rail 5 + word reversal, Spanish (new)', steps: 'rail 5\nwordrev',
    ct: 'SCA ASYNO GCRO\nNR SUIBLDCO N AAUSDN DRIEI\nNRPUI R TOILUDVAA\nSOLA MLIRCOALAÁCSOM P',
    pt: 'ROSAS Y COGNAC\nUN BRINDIS EN LA OSCURIDAD\nUN RITUAL PRIVADO\nCÁMARAS COMO POLILLAS' },
  { id: '21', name: '#21 Caesar 18 + Atbash, words shuffled (new)', steps: 'caesar 18\natbash', anagram: true,
    ct: 'WHW DAO HDBOQP DVHE VBFHZ DQAD\nTDFPAD TU ADO HXWD\nOZNUW UDZDFPW UEH QZDC\nXGDQT DAO SWDWP',
    pt: 'ALL THE GREATS MADE MAGIC HERE\nECHOES ON THE LAKE\nUNTIL SILENCE AND FIRE\nBROKE THE SPELL',
    note: 'The decoder output is shuffled words; the self-test checks that each word has the same letters as the plaintext word.' },
  { id: '15', name: '#15 reversal (new)', steps: 'reverse', ct: 'DRAHEBOTSAHGNIHTYREVETON', pt: 'NOTEVERYTHINGHASTOBEHARD' },
  { id: '29c', name: '#29 coordinates, rail 4 (new)', steps: 'rail 4', ct: '342316402S42 97 07', pt: '33S 414620 4209772' },
  { id: '9', name: '#9 rail 8 (u/pgpndw)', steps: 'rail 8',
    ct: 'ANE VEAMRPGT Y\nAE KDPA ROIILNEC SS BETE\nTHHTEE   NHTOIO LWRLE\nB ODRTNEHAV  EHSAIELDS',
    pt: 'AN EMPTY GRAVE\nA PRIEST CLOAKED IN BEES\nTHE TOWER ON THE HILL\nBOTH HIDES AND REVEALS' },
  { id: '13', name: '#13 rail 6, Spanish (u/pgpndw; accents restored)', steps: 'rail 6',
    ct: 'U ANASRARIR RNETE IIT\nN ANPCIAISÍÓ SN\nR EESACDOÍL BNAOEAMR\nC AISDELUOEDDN IAAU DN',
    pt: 'UNA TIERRA SIN TIERRA\nNACIÓN SIN PAÍS\nRECLAMO DE SOBERANÍA\nCIUDADANOS DE UN IDEAL' },
  { id: '16', name: '#16 Atbash, French (u/pgpndw)', steps: 'atbash',
    ct: "JFZGIV SLNNVH LMG WLINR RXR\nWVNZR MFMKI ÊGIVN LFIIZ\nWVFCÉ TORHV HVMWV FRO\nFMILR H'RMX ORMV",
    pt: "QUATRE HOMMES ONT DORMI ICI\nDEMAI NUNPR ÊTREM OURRA\nDEUXÉ GLISE SENDE UIL\nUNROI S'INC LINE" },
  { id: '17', name: '#17 rail 5 (u/pgpndw)', steps: 'rail 5',
    ct: 'fetildeevi  ryeffrnt oi\nbvdueee torlt h ihmwfe\niios nfg t  lsteoh',
    pt: 'five filed for eternity\nbut whoever filed them\nis lost in the fog' },
  { id: '18', name: '#18 rail 5 (u/pgpndw)', steps: 'rail 5',
    ct: 'wlushilspr ew  eagr tertoehs\nw n nhehigphigehansoanntpe tpe psp\nppitll ewtsibeaco hacomsipe l rstlpp\nTodhtrnsecyi  a roFgn',
    pt: 'where will the superstars go\nwhen the happenings stop happening\nplastic people with plastic problems\nThe Factory grinds on' },
  { id: '28', name: '#28 hex + Atbash + rail 5 (u/pgpndw)', steps: 'hex\natbash\nrail 5', noRoundtrip: true,
    ct: '0A 65 6C 73 72 20 6D 68 6C 6F 76 20 20 69 6F 74 67 76 76 7A 73\n67 6F 6C 73 76 20 6C 6E 76 76 6E 69 20 67 66 73 68 68 0A\n68 77 62 78 76 20 7A 20 7A 74 79 69 6E 65 6D 62 74 76 76 20 6D\n7A 76 20 69 77 6E 76 20 66 77 6E 6D 69 7A 0A\n79 7A 6D 66 73 67 72 76 72 64 20 7A 77 6F 20 69 6E 2E 67 76 0A',
    pt: 'village on the shore\nthe steel mushroom\nscavenged by gray men\na murdered man\nbuilt what remained.',
    note: 'The image wraps the hex into 5 display lines; a display line break that is not 0A stands for a newline.' },
  { id: '30', name: '#30 rail 4 + Caesar 5 on line 3, words shuffled (u/pgpndw)', steps: 'rail 4\ncaesar -5 3', anagram: true,
    ct: 'irsrtsu t edeffusfudo eoing\nlsaeee tnelssaispsug \nFmjqiy ywuqsjtxs n wl',
    pt: 'furious fists grounded feet\nuseless against sleep\nAnd the stronger pill' },
  { id: '8s', name: '#8 side text, rail 2 (u/pgpndw)', steps: 'rail 2', ct: 'TEEI OSF ETA H ESHR SN AESA TTEFAT', pt: 'THERE IS NO SAFE SEAT AT THE FEAST' },
  { id: '32', name: '#32 what3words, rail 3 (u/pgpndw, u/LeppyR64)', steps: 'rail 3', ct: '/AEBRER/PNHR.UESSRES/TSY.V', pt: '///PANTHERS.BUYERS.SERVERS' },
  { id: '33', name: '#33 UTM, rail 8 (u/pgpndw)', steps: 'rail 8', ct: '33060U75 556 50469', pt: '30U 654960 5763055' },
  { id: '34', name: '#34 rail 7 (u/pgpndw; image has U for O)', steps: 'rail 7', ct: 'HTAUELHLF  NMOO', pt: 'HALF MOON HUTEL' },
  { id: '20', name: '#20 what3words, Caesar −9 (u/pgpndw)', steps: 'caesar -9', ct: '///OUXXMYUJRW.UNWPCQB.NGYNACB', pt: '///FLOODPLAIN.LENGTHS.EXPERTS' },
  { id: '23w', name: '#23 what3words, Atbash + Caesar 5 (u/pgpndw)', steps: 'atbash\ncaesar 5', ct: '///xensqrwce.mpaacx.lqhwc', pt: '///harmonica.speech.toxic' },
  { id: '16s', name: '#16 vertical, Atbash + reverse (u/pgpndw)', steps: 'atbash\nreverse', ct: 'PF.TIL.IWSI.DDD', pt: 'WWW.RHDR.ORG.UK' },
  { id: '14', name: '#14 ROT13 (u/pgpndw)', steps: 'caesar 13', ct: 'naql ohvyg ure n cynfgvp gbzo', pt: 'andy built her a plastic tomb' },
];
function sameLetters(a, b) {
  const wa = a.split('\n').map(l => l.split(/\s+/).filter(x => x)), wb = b.split('\n').map(l => l.split(/\s+/).filter(x => x));
  if (wa.length !== wb.length) return false;
  for (let i = 0; i < wa.length; i++) {
    if (wa[i].length !== wb[i].length) return false;
    for (let j = 0; j < wa[i].length; j++) {
      const s1 = wa[i][j].toUpperCase().split('').sort().join(''), s2 = wb[i][j].toUpperCase().split('').sort().join('');
      if (s1 !== s2) return false;
    }
  }
  return true;
}

/* ---------- tool UI ---------- */
const $ = (id) => document.getElementById(id);
function loadPreset(id) {
  const p = PRESETS.find(x => x.id === id);
  $('tlSteps').value = p.steps.replace(/\n/g, '\n'); $('tlCt').value = p.ct; $('tlPt').value = decode(p.ct, p.steps);
  $('tlNote').textContent = (p.note || '') + (p.anagram ? ' Answer: ' + p.pt.replace(/\n/g, ' / ') : '');
}
function initTool() {
  const sel = $('tlPreset');
  PRESETS.forEach(p => { const o = document.createElement('option'); o.value = p.id; o.textContent = p.name; sel.appendChild(o); });
  $('tlLoad').onclick = () => loadPreset(sel.value);
  sel.onchange = () => loadPreset(sel.value);
  $('tlDec').onclick = () => { try { $('tlPt').value = decode($('tlCt').value, $('tlSteps').value); } catch (e) { $('tlNote').textContent = e.message; } };
  $('tlEnc').onclick = () => { try { $('tlCt').value = encode($('tlPt').value, $('tlSteps').value); } catch (e) { $('tlNote').textContent = e.message; } };
  loadPreset(PRESETS[0].id);
}
function selfTest() {
  const rows = []; let fails = 0;
  PRESETS.forEach(p => {
    let ok1, ok2 = true, d = '';
    try {
      d = decode(p.ct, p.steps);
      ok1 = p.anagram ? sameLetters(d, p.pt) : d === p.pt;
      if (!p.noRoundtrip) ok2 = encode(d, p.steps) === p.ct;
      if (!p.noRoundtrip && !p.anagram) ok2 = ok2 && encode(p.pt, p.steps) === p.ct;
    } catch (e) { ok1 = false; d = e.message; }
    if (!(ok1 && ok2)) fails++;
    rows.push(`<tr><td>${p.name}</td><td class="${ok1 ? 'pass' : 'fail'}">${ok1 ? 'PASS' : 'FAIL'}</td><td class="${ok2 ? 'pass' : 'fail'}">${p.noRoundtrip ? 'n/a' : (ok2 ? 'PASS' : 'FAIL')}</td></tr>`);
  });
  $('selftest').innerHTML = `<p><b class="${fails ? 'fail' : 'pass'}" id="selftestSummary">${fails ? fails + ' FAILED' : 'ALL ' + PRESETS.length + ' PRESETS PASS'}</b></p>` +
    '<table><tr><th>preset</th><th>decode = answer</th><th>encode round-trip</th></tr>' + rows.join('') + '</table>';
}

/* ---------- rail-fence visualizer ---------- */
const RF = [];
PRESETS.forEach(p => {
  const st = parseSteps(p.steps);
  if (!st.length || st[0].op !== 'rail') return;
  p.ct.split('\n').forEach((l, i) => { const r = st[0].r[Math.min(i, st[0].r.length - 1)]; if (l.trim()) RF.push({ label: `${p.name.split(' ')[0]} line ${i + 1} (${r} rails)`, ct: l, r }); });
});
let rfIdx = 0, rfK = -1, rfTimer = null;
function rfDraw() {
  const L = RF[rfIdx], pt = Array.from(railDec(L.ct, L.r, 0)), n = pt.length, pat = railPattern(n, L.r, 0), ord = railOrder(n, L.r, 0);
  const posOf = new Array(n); ord.forEach((pos, k) => { posOf[pos] = k; });
  let h = '';
  for (let row = 0; row < L.r; row++) {
    h += '<tr>';
    for (let i = 0; i < n; i++) {
      if (pat[i] !== row) { h += '<td></td>'; continue; }
      const k = posOf[i], cls = k === rfK ? 'on' : (k < rfK || rfK === n ? 'done' : 'ch');
      h += `<td class="${cls}">${pt[i] === ' ' ? '·' : pt[i]}</td>`;
    }
    h += '</tr>';
  }
  $('rfGrid').innerHTML = h;
  const ct = Array.from(L.ct);
  $('rfCt').innerHTML = 'ciphertext: ' + ct.map((ch, k) => `<span class="${k === rfK ? 'on' : (k < rfK || rfK === n ? 'done' : '')}">${ch === ' ' ? '·' : ch}</span>`).join('') +
    '<br>plaintext: <b>' + pt.join('').replace(/ /g, '·') + '</b>';
  $('rfInfo').textContent = rfK >= 0 && rfK < n ? `ciphertext char ${rfK + 1} of ${n} sits at plaintext position ${ord[rfK] + 1} on rail ${pat[ord[rfK]] + 1}` : '';
}
function initRF() {
  const sel = $('rfSel');
  RF.forEach((x, i) => { const o = document.createElement('option'); o.value = i; o.textContent = x.label; sel.appendChild(o); });
  sel.onchange = () => { rfIdx = +sel.value; rfK = -1; rfDraw(); };
  $('rfNext').onclick = () => { rfK = Math.min(rfK + 1, Array.from(RF[rfIdx].ct).length); rfDraw(); };
  $('rfPrev').onclick = () => { rfK = Math.max(rfK - 1, -1); rfDraw(); };
  $('rfAll').onclick = () => { rfK = Array.from(RF[rfIdx].ct).length; rfDraw(); };
  $('rfPlay').onclick = () => {
    if (rfTimer) { clearInterval(rfTimer); rfTimer = null; return; }
    rfK = -1; rfTimer = setInterval(() => { rfK++; rfDraw(); if (rfK >= Array.from(RF[rfIdx].ct).length) { clearInterval(rfTimer); rfTimer = null; } }, 180);
  };
  rfDraw();
}

/* ---------- Vigenere visualizer ---------- */
function vgDraw() {
  const p = PRESETS.find(x => x.id === $('vgSel').value), st = parseSteps(p.steps)[0];
  const K = Array.from(st.key.toUpperCase()).map(ch => (ch.charCodeAt(0) - 65 + st.shift) % 26);
  let pos = 0, h = '';
  p.ct.split('\n').forEach((line, li) => {
    if (st.phases && st.phases[li] !== undefined) pos = st.phases[li];
    Array.from(line).forEach(ch => {
      if (!isLetter(ch)) { h += `<div class="col sp"><span>${ch === ' ' ? '&nbsp;' : ch}</span></div>`; return; }
      const k = K[pos % K.length], x = ch.toUpperCase().charCodeAt(0) - 65, pl = String.fromCharCode(65 + (x - k + 26) % 26);
      h += `<div class="col"><span>${ch}</span><span class="k">${String.fromCharCode(65 + k)}</span><span class="p">${pl}</span><span class="s">${k}</span></div>`;
      pos++;
    });
    h += '<div style="flex-basis:100%;height:6px"></div>';
  });
  $('vgOut').innerHTML = h;
}
function initVG() { $('vgSel').onchange = vgDraw; vgDraw(); }

initTool(); initRF(); initVG(); selfTest();
