"""Build ../index.html (self-contained report) from the transcription, key, boxes and result files.
Usage: python3.11 -I work/build_report.py   (run from the report folder)"""
import sys, os, json, html
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import transcription as T, key as K

boxes = json.load(open(os.path.join(ROOT, 'results/boxes.json')))
lex = json.load(open(os.path.join(ROOT, 'results/lexicon.json')))
controls = json.load(open(os.path.join(ROOT, 'results/controls.json')))
blind = json.load(open(os.path.join(ROOT, 'results/blind_best.json')))
fix1 = json.load(open(os.path.join(ROOT, 'results/sa_fix1.json')))
letter = json.load(open(os.path.join(ROOT, 'results/letter_deadend.json')))
cmuchk = json.load(open(os.path.join(ROOT, 'results/cmu_check.json')))
thread = json.load(open(os.path.join(ROOT, 'src/reddit/thread.json')))
IMG = 'src/reddit/p74cen4bvuye1.jpg'
IMW, IMH = 1160, 804
esc = html.escape

# ---------- data for JS ----------
sheet = json.load(open(os.path.join(ROOT, 'results/sheet.json')))
LC = [62, 145, 238, 330, 410, 500, 590, 662, 745]   # line centres (same as work/boxes.py)
BAND = 50                                           # half-height of the nominal writing band
glyph_rows = []   # per line: list of words: list of [id, box, cell]
for li, (ln, bx, cl_) in enumerate(zip(T.LINES, boxes, sheet['cells'])):
    it = iter(zip(bx, cl_)); row = []
    for w in ln.split():
        ww = []
        for g in w:
            b, c = next(it)
            ww.append([g, b, c, b[1] - (LC[li] - BAND)])
        row.append(ww)
    glyph_rows.append(row)
SIGN = {g: {'u': T.GLYPHS[g][0], 'desc': T.GLYPHS[g][1], 'ipa': K.KEY[g][0], 'hint': K.KEY[g][1]} for g in T.GLYPHS}
ENC = {'l': 'a', 'aɪ': 'T', 'k': 'K', 's': 'f', 'ɪ': 'z', 'eɪ': 'c', 'd': 'J', 'ə': 'D', 'z': 'S', 'w': 'm', 'θ': 'p', 'ɛ': 'w',
       'ɜː': 'w', 't': 'x', 'i': 'Y', 'ŋ': 'd', 'n': 'U', 'b': 'B', 'p': 'b', 'oʊ': 'W', 'uː': 'I', 'f': '3', 'g': 'g', 'ð': 'l',
       'ɹ': '9', 'm': 'R', 'aʊ': 'Q', 'æ': 's', 'ɔː': 'q', 'ɒ': 'O', 'ɪə': 'i', 'ɛə': 'e', 'h': 'j'}
DATA = {'rows': glyph_rows, 'sign': SIGN, 'gloss': K.GLOSS, 'enc': ENC, 'lex': lex, 'imw': IMW, 'imh': IMH, 'img': IMG,
        'sheet': {'w': sheet['w'], 'h': sheet['h']}, 'band': BAND}

# ---------- helpers ----------
first_occ = {}
for row in glyph_rows:
    for w in row:
        for o in w:
            first_occ.setdefault(o[0], o)
def sprite(g, h=34, occ=None, banded=False):
    """Masked cut-out from img/glyph_sheet.png. banded=True keeps the sign's height within the writing band (dots sit low)."""
    o = occ or first_occ[g]
    cx, cy, cw, ch = o[2]
    if banded:
        sc = h / (2 * BAND)
        top = max(0, (o[3] - 3) * sc)
        inner = (f'<span class="spr" style="width:{cw*sc:.1f}px;height:{ch*sc:.1f}px;margin-top:{top:.1f}px;'
                 f'background-size:{sheet["w"]*sc:.1f}px {sheet["h"]*sc:.1f}px;background-position:{-cx*sc:.1f}px {-cy*sc:.1f}px"></span>')
        return f'<span class="band" style="height:{max(h, top + ch*sc):.1f}px">{inner}</span>'
    sc = min(h / max(50, ch), 1.0)
    return (f'<span class="spr" style="width:{cw*sc:.1f}px;height:{ch*sc:.1f}px;background-size:{sheet["w"]*sc:.1f}px {sheet["h"]*sc:.1f}px;'
            f'background-position:{-cx*sc:.1f}px {-cy*sc:.1f}px"></span>')

counts = Counter(g for ln in T.LINES for g in ln if g != ' ')
counts_m = Counter()
for g, n in counts.items(): counts_m['c' if g == 'L' else g] += n
words_of = {}
for ln, gl in zip(T.LINES, K.GLOSS):
    for w, e in zip(ln.split(), gl):
        for g in set(w):
            gg = 'c' if g == 'L' else g
            words_of.setdefault(gg, [])
            if e not in words_of[gg]: words_of[gg].append(e)
wl = Counter(len(w) for w in T.words())

# ---------- tables ----------
key_rows = []
for g, n in counts_m.most_common():
    forms = sprite(g) + (sprite('L') if g == 'c' else '')
    ids = 'c, L' if g == 'c' else g
    look = esc(T.GLYPHS[g][0]) + (' / &lt;' if g == 'c' else '')
    desc = esc(T.GLYPHS[g][1]) + (' / angular &lt; (the same sign drawn sharper; same sound)' if g == 'c' else '')
    key_rows.append(f'<tr data-g="{g}"><td>{forms}</td><td class="big2">{look}</td><td class="mono">{ids}</td>'
                    f'<td class="ipa">/{esc(K.KEY[g][0])}/</td><td>{esc(K.KEY[g][1])}</td><td class="num">{n}</td>'
                    f'<td class="small">{esc(", ".join(words_of[g]))}</td><td class="small">{desc}</td></tr>')
SOUNDS = [
 ('Consonants', [('p', 'b'), ('b', 'B'), ('t', 'x'), ('d', 'J'), ('k', 'K'), ('g', 'g'), ('f', '3'), ('v', None), ('θ', 'p'), ('ð', 'l'),
                 ('s', 'f'), ('z', 'S'), ('ʃ', None), ('ʒ', None), ('tʃ', None), ('dʒ', None), ('h', 'j'), ('m', 'R'), ('n', 'U'),
                 ('ŋ', 'd'), ('l', 'a'), ('ɹ', '9'), ('w', 'm'), ('j (y)', None)]),
 ('Short and long vowels', [('ɪ (sit)', 'z'), ('i (see)', 'Y'), ('ɛ (wet)', 'w'), ('ɜː (word, heard)', 'w'), ('æ (and)', 's'),
                 ('ɒ (want)', 'O'), ('ɔː (import-)', 'q'), ('ə / ʌ (the, but, un-)', 'D'), ('uː (to)', 'I'), ('ʊ (book)', None), ('ɑː (car)', None)]),
 ('Diphthongs', [('eɪ (take)', 'c'), ('aɪ (like)', 'T'), ('aʊ (down)', 'Q'), ('oʊ (go)', 'W'), ('ɪə (fear)', 'i'), ('ɛə (there)', 'e'),
                 ('ɔɪ (boy)', None), ('ʊə (tour)', None)]),
]
snd_rows = []
for grp, items in SOUNDS:
    snd_rows.append(f'<tr><th colspan="4">{grp}</th></tr>')
    for s, g in items:
        if g:
            extra = sprite('L') if g == 'c' else ''
            snd_rows.append(f'<tr data-g="{g}"><td class="ipa">/{esc(s)}/</td><td>{sprite(g)}{extra}</td><td class="big2">{esc(T.GLYPHS[g][0])}</td>'
                            f'<td class="small">{esc(", ".join(words_of[g]))}</td></tr>')
        else:
            snd_rows.append(f'<tr class="na"><td class="ipa">/{esc(s)}/</td><td colspan="3" class="small">not in this message (OP: the system has &ldquo;way more than 26 characters&rdquo;)</td></tr>')

freq_rows = ''.join(f'<tr><td>{sprite(g, 26)}</td><td class="big2">{esc(T.GLYPHS[g][0])}{" / &lt;" if g == "c" else ""}</td><td class="num">{n}</td>'
                    f'<td class="num">{100*n/137:.1f}%</td><td class="ipa">/{esc(K.KEY[g][0])}/</td></tr>' for g, n in counts_m.most_common())

def ctrl_summary(kind):
    rows = [o for o in controls if o['kind'] == kind]
    idx = sorted({o['idx'] for o in rows})
    best = [max((o for o in rows if o['idx'] == i), key=lambda o: o['score']) for i in idx]
    return best
real_b = ctrl_summary('real')[0]; shuf_b = ctrl_summary('shuffled'); plant_b = ctrl_summary('planted')
shuf_scores = sorted(b['score'] for b in shuf_b); shuf_match = sorted(b['matched'] for b in shuf_b)

# interlinear
inter = []
for li, (row, gl) in enumerate(zip(glyph_rows, K.GLOSS)):
    ws = []
    for wi, (w, e) in enumerate(zip(row, gl)):
        cells = ''.join(f'<span class="ig" data-g="{"c" if o[0] == "L" else o[0]}">{sprite(o[0], 46, o, banded=True)}<span class="iu">{esc(T.GLYPHS[o[0]][0])}</span>'
                        f'<span class="ip">{esc(K.KEY[o[0]][0])}</span></span>' for o in w)
        ws.append(f'<span class="iw"><span class="igs">{cells}</span><span class="ie">{esc(e)}</span></span>')
    inter.append(f'<div class="iline"><span class="lno">{li+1}</span>{"".join(ws)}</div>')

trans_txt = '\n'.join(T.pretty(ln) for ln in T.LINES)
ids_txt = '\n'.join(T.LINES)
ipa_txt = '\n'.join(' '.join('/' + ''.join(K.KEY[g][0] for g in w) + '/' for w in ln.split()) for ln in T.LINES)
poem = [' '.join(g) for g in K.GLOSS]
poem_html = '<br>'.join(esc(p[0].upper() + p[1:]) for p in poem)

cmu_bad = [r for r in cmuchk if not r['exact']]
cmu_rows = ''.join(f'<tr><td>{esc(r["word"])}</td><td class="ipa">/{esc(r["ipa"])}/</td><td class="mono small">{esc(" | ".join(r["cmu"]))}</td></tr>' for r in cmu_bad)

blind_lines = []
right = set()
for li, (dl, gl) in enumerate(zip(blind['decoded'], K.GLOSS)):
    blind_lines.append(' '.join(f'<b class="ok">{esc(a)}</b>' if a == b else f'<span class="bad">{esc(a)}</span>' for a, b in zip(dl, gl)))
n_blind_right = sum(a == b for dl, gl in zip(blind['decoded'], K.GLOSS) for a, b in zip(dl, gl))

com = {c['id']: c for c in thread['comments']}
def cl(cid, text):
    return f'<a href="{esc(com[cid]["permalink"])}">{esc(text)}</a>'

# thumbnail-ish overlay labels are made in JS
CSS = r"""
:root{--bg:#fafaf8;--fg:#1d1d1b;--muted:#666662;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;--warn:#a4400f;--warn-bg:#fbeadf;--hl:#e0452b;--same:#ffd84a;
--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:1.6rem;margin:0 0 4px;line-height:1.25}
h2{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}
h3{font-size:1rem;margin:22px 0 6px}
p{margin:8px 0}.sub{color:var(--muted);margin-bottom:18px}
code,.mono{font-family:var(--mono);font-size:.9em}
a{color:var(--accent)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
.status{background:var(--accent-bg);border-color:var(--accent)}
.status .big{font-size:1.15rem;font-weight:600;line-height:1.5}
.label{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
table{border-collapse:collapse;font-size:.9rem}
th,td{border-bottom:1px solid var(--line);padding:4px 10px;text-align:left;vertical-align:middle}
th{color:var(--muted);font-weight:600}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;font-family:var(--mono);white-space:nowrap}
ul,ol{margin:6px 0 6px 22px;padding:0}li{margin:4px 0}
.small{font-size:.86rem;color:var(--muted)}
details{margin:8px 0}summary{cursor:pointer;color:var(--muted);font-size:.92rem}
blockquote{margin:10px 0;padding:6px 14px;border-left:3px solid var(--line);background:var(--card)}
.btn{font:inherit;font-size:.88rem;padding:4px 12px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;cursor:pointer}
.btn:hover{border-color:var(--accent)}.btn.on{border-color:var(--accent);background:var(--accent-bg)}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0}
textarea,input[type=text]{font-family:var(--mono);font-size:.9rem;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:6px 8px;width:100%}
textarea{min-height:64px;resize:vertical}
nav.toc{font-size:.92rem;columns:2;column-gap:30px}nav.toc a{display:block;padding:1px 0}
pre{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow-x:auto;font-family:var(--mono);font-size:.92rem;line-height:1.5}
.spr{display:inline-block;background-image:url(img/glyph_sheet.png);background-repeat:no-repeat;vertical-align:middle;margin:0 1px}
.band{display:inline-flex;align-items:flex-start;vertical-align:top}
.big2{font-size:1.25rem}
.ipa{font-family:"Doulos SIL","Charis SIL","Lucida Grande","Arial Unicode MS",system-ui,sans-serif;white-space:nowrap}
tr.na td{color:#9a9a92}
tr.hl td{background:var(--same)}
.poem{font-family:Georgia,"Times New Roman",serif;font-size:1.18rem;line-height:1.6;margin:8px 0 4px 4px}
/* overlay */
#ov{position:relative;max-width:1160px;margin:8px 0;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#fff}
#ov img{display:block;width:100%;height:auto}
.bx{position:absolute;border:1.5px solid transparent;border-radius:3px;cursor:pointer}
.bx:hover,.bx.same{border-color:var(--hl);background:rgba(255,216,74,.35)}
.bx .lb{position:absolute;left:50%;top:100%;transform:translateX(-50%);font-size:12px;line-height:1;color:#1a3fbf;background:rgba(255,255,255,.85);padding:1px 2px;border-radius:2px;white-space:nowrap;pointer-events:none;font-family:"Lucida Grande","Arial Unicode MS",sans-serif}
.wb{position:absolute;pointer-events:none;color:#0b6e4f;font:600 13px system-ui,sans-serif;background:rgba(227,243,236,.92);padding:0 3px;border-radius:3px;white-space:nowrap}
#ovinfo{min-height:1.6em;font-size:.95rem}
/* interlinear */
.iline{display:flex;flex-wrap:wrap;gap:8px 22px;align-items:flex-start;padding:10px 0;border-bottom:1px dashed var(--line)}
.lno{color:var(--muted);font:12px var(--mono);width:16px;padding-top:14px}
.iw{display:inline-flex;flex-direction:column;align-items:center}
.igs{display:flex;gap:1px;align-items:flex-end}
.ig{display:inline-flex;flex-direction:column;align-items:center;padding:1px 2px;border-radius:4px;cursor:pointer}
.ig.same{background:var(--same)}
.iu{font-size:.8rem;color:var(--muted);line-height:1.1}
.ip{font-size:.92rem;color:#1a3fbf;line-height:1.2;font-family:"Lucida Grande","Arial Unicode MS",sans-serif}
.ie{font-family:Georgia,serif;font-size:1.05rem;margin-top:2px;color:var(--accent);font-weight:600}
.ok{color:var(--accent)}.bad{color:#9a9a92;text-decoration:line-through}
.pal{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0}
.pal button{font:inherit;padding:2px 4px;border:1px solid var(--line);background:var(--card);border-radius:5px;cursor:pointer;display:inline-flex;flex-direction:column;align-items:center;min-width:34px}
.pal button:hover{border-color:var(--accent)}
.pal button small{font-size:.72rem;color:#1a3fbf}
.out{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-height:3em;margin:6px 0}
.ow{display:inline-flex;flex-direction:column;align-items:center;margin:4px 12px 4px 0;vertical-align:top}
.miss{color:var(--hl);font-weight:600}
"""

JS = r"""
const D = __DATA__;
const S = D.sign;
const canon = g => g === 'L' ? 'c' : g;
// ---------- overlay ----------
const ov = document.getElementById('ov');
const info = document.getElementById('ovinfo');
let labelMode = 'none';
const bxs = [];
D.rows.forEach((row, li) => row.forEach((w, wi) => {
  w.forEach(([g, b]) => {
    const d = document.createElement('div'); d.className = 'bx';
    d.style.left = (b[0] - 3) / D.imw * 100 + '%'; d.style.top = (b[1] - 3) / D.imh * 100 + '%';
    d.style.width = (b[2] - b[0] + 6) / D.imw * 100 + '%'; d.style.height = (b[3] - b[1] + 6) / D.imh * 100 + '%';
    d.dataset.g = canon(g);
    const lb = document.createElement('span'); lb.className = 'lb'; lb.textContent = ''; d.appendChild(lb);
    d.addEventListener('mouseenter', () => { hiSign(canon(g)); info.innerHTML = `Line ${li + 1}, word ${wi + 1} (<b>${D.gloss[li][wi]}</b>): sign <b>${S[g].u}</b> = <b>/${S[g].ipa}/</b> (${S[g].hint}); ${S[g].desc}.`; });
    d.addEventListener('mouseleave', () => hiSign(null));
    ov.appendChild(d); bxs.push(d);
  });
  // word label above the word
  const x0 = Math.min(...w.map(e => e[1][0])), y0 = Math.min(...w.map(e => e[1][1]));
  const wb = document.createElement('div'); wb.className = 'wb'; wb.textContent = D.gloss[li][wi];
  wb.style.left = x0 / D.imw * 100 + '%'; wb.style.top = Math.max(0, y0 - 18) / D.imh * 100 + '%'; wb.style.display = 'none';
  ov.appendChild(wb);
}));
function hiSign(g) {
  document.querySelectorAll('.bx,.ig').forEach(e => e.classList.toggle('same', g !== null && e.dataset.g === g));
  document.querySelectorAll('tr[data-g]').forEach(e => e.classList.toggle('hl', g !== null && e.dataset.g === g));
}
function setLabels(m) {
  labelMode = m;
  document.querySelectorAll('[data-lm]').forEach(b => b.classList.toggle('on', b.dataset.lm === m));
  bxs.forEach(d => { d.querySelector('.lb').textContent = m === 'ipa' ? S[d.dataset.g].ipa : ''; });
  document.querySelectorAll('.wb').forEach(e => e.style.display = m === 'word' ? 'block' : 'none');
}
document.querySelectorAll('[data-lm]').forEach(b => b.addEventListener('click', () => setLabels(b.dataset.lm)));
document.querySelectorAll('.ig,tr[data-g]').forEach(e => {
  e.addEventListener('mouseenter', () => hiSign(e.dataset.g));
  e.addEventListener('mouseleave', () => hiSign(null));
});
// ---------- sprites ----------
const firstOcc = {};
D.rows.forEach(r => r.forEach(w => w.forEach(o => { if (!firstOcc[o[0]]) firstOcc[o[0]] = o; })));
function spr(g, h) {
  const o = firstOcc[g], [cx, cy, cw, ch] = o[2], sc = h / (2 * D.band), top = Math.max(0, (o[3] - 3) * sc);
  return `<span class="band" style="height:${Math.max(h, top + ch * sc).toFixed(1)}px"><span class="spr" style="width:${(cw * sc).toFixed(1)}px;height:${(ch * sc).toFixed(1)}px;margin-top:${top.toFixed(1)}px;background-size:${(D.sheet.w * sc).toFixed(1)}px ${(D.sheet.h * sc).toFixed(1)}px;background-position:${(-cx * sc).toFixed(1)}px ${(-cy * sc).toFixed(1)}px"></span></span>`;
}
// ---------- decoder ----------
const rev = {};
for (const [w, p] of Object.entries(D.lex)) { const k = p.replace(/ /g, ''); (rev[k] = rev[k] || []).push(w); }
function decodeWord(ids) {
  const sounds = [...ids].map(g => S[g] ? S[g].ipa : '?');
  // w = ɛ or ɜː: try both
  let cands = [''];
  for (const s of sounds) {
    const opts = s === 'ɛ/ɜː' ? ['ɛ', 'ɜː'] : [s];
    cands = cands.flatMap(c => opts.map(o => c + o));
  }
  const hits = [];
  cands.forEach(c => (rev[c] || []).forEach(w => { if (!hits.includes(w)) hits.push(w); }));
  return { ipa: sounds.join(''), hits };
}
function runDecode() {
  const txt = document.getElementById('decin').value;
  const out = document.getElementById('decout');
  out.innerHTML = txt.split('\n').map(line => line.trim().split(/\s+/).filter(Boolean).map(w => {
    const bad = [...w].filter(g => !S[g]);
    if (bad.length) return `<span class="ow"><span class="miss">${w}</span><span class="small">unknown id(s) ${bad.join(' ')}</span></span>`;
    const r = decodeWord(w);
    return `<span class="ow"><span>${[...w].map(g => spr(g, 44)).join('')}</span><span class="ipa">/${r.ipa}/</span><b class="ok">${r.hits.slice(0, 3).join(' / ') || '?'}</b></span>`;
  }).join('')).join('<br>');
}
document.getElementById('decin').addEventListener('input', runDecode);
const pal = document.getElementById('pal');
Object.keys(S).filter(g => g !== 'L').forEach(g => {
  const b = document.createElement('button'); b.title = `${g}: ${S[g].desc}`;
  b.innerHTML = spr(g, 34) + `<small>${S[g].ipa}</small>`;
  b.addEventListener('click', () => { const t = document.getElementById('decin'); t.value += g; runDecode(); });
  pal.appendChild(b);
});
document.getElementById('decspace').addEventListener('click', () => { const t = document.getElementById('decin'); t.value += ' '; runDecode(); });
document.getElementById('decclear').addEventListener('click', () => { document.getElementById('decin').value = ''; runDecode(); });
document.getElementById('decpoem').addEventListener('click', () => { document.getElementById('decin').value = D.rows.map(r => r.map(w => w.map(e => e[0]).join('')).join(' ')).join('\n'); runDecode(); });
// ---------- encoder ----------
const SND = Object.keys(D.enc).sort((a, b) => b.length - a.length);
function tokIPA(s) { const out = []; let i = 0; while (i < s.length) { if (s[i] === ' ') { i++; continue; } const m = SND.find(x => s.startsWith(x, i)) || ['tʃ', 'dʒ', 'ʊə', 'ɔɪ', 'ɑː'].find(x => s.startsWith(x, i)); if (m) { out.push(m); i += m.length; } else { out.push(s[i]); i++; } } return out; }
function runEncode() {
  const txt = document.getElementById('encin').value;
  const out = document.getElementById('encout'); const ids = [];
  out.innerHTML = txt.split('\n').map(line => line.split(/\s+/).filter(Boolean).map(tok => {
    let sounds, label;
    const m = tok.match(/^\/(.+)\/$/);
    if (m) { sounds = tokIPA(m[1]); label = tok; }
    else {
      const w = tok.toLowerCase().replace(/[^a-z']/g, '');
      if (!w) return '';
      if (!D.lex[w]) return `<span class="ow"><span class="miss">${w}?</span><span class="small">not in word list; type /ipa/</span></span>`;
      sounds = D.lex[w].split(' '); label = w;
    }
    let idw = '';
    const html = sounds.map(s => { const g = D.enc[s]; if (g) { idw += g; return spr(g, 44); } idw += '?'; return `<span class="miss">[${s}]</span>`; }).join('');
    ids.push(idw);
    return `<span class="ow"><span>${html}</span><span class="ipa">/${sounds.join('')}/</span><span class="small">${label}</span></span>`;
  }).join('')).join('<br>');
  document.getElementById('encids').textContent = ids.join(' ');
}
document.getElementById('encin').addEventListener('input', runEncode);
runEncode(); runDecode(); setLabels('none');
"""

H = []
title = 'First “more challenging” code (r/codes 1keyead): a home-made phonetic script of Greek and Latin letters, solved: a short poem about cicadas'
H.append(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)}</title><style>{CSS}</style></head><body><main>')
H.append(f'<h1>{esc(title)}</h1>')
H.append('<div class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/1keyead/this_is_my_first_time_making_what_i_would_call_a/">1keyead</a> '
         '“This is my first time making what I would call a more challenging code (for me!)” by u/Dapper-Cry6283 (account since deleted), 5 May 2025, flair “Unsolved”. Report written 2026-12-26.</div>')
H.append(f'''<div class="card status"><div class="label">Result: solved</div>
<div class="poem">{poem_html}</div>
<p class="big" style="font-size:1rem;font-weight:500">Each sign stands for one <b>English sound</b>, not a letter: a private phonetic alphabet made of Greek letters (α β γ δ λ μ π ψ Σ Θ Ω), Latin letters (K f w x b e i j O), and a few home-made marks (a dot, ⌋, a hooked stem, a flagged stem…). The OP confirmed &ldquo;phonetic&rdquo; in the thread. I broke it with a word-level solver over the CMU pronouncing dictionary (its blind run already produced &ldquo;to go to the trees&rdquo; and &ldquo;so the cicada screams&rdquo;) and finished it by hand from the context (wet wings → <i>wanting</i>, <i>fear</i>, <i>there</i>). All 36 words read under one key of 32 signs; 32 of the 36 match a dictionary pronunciation exactly, and the other 4 are close (see <a href="#accent">pronunciation notes</a>).</p>
<p class="small" style="margin:4px 0 0">Nobody had solved it in the thread. u/YefimShifrin transcribed it into Latin letters and asked &ldquo;Is it phonetic?&rdquo;, and the OP answered &ldquo;Yes!&rdquo;. His transcription and mine agree sign for sign. Open points: <i>messy</i> or <i>mercy</i> (the OP uses one sign for the vowels of <i>wet</i> and <i>words</i>), and <i>there there</i> or <i>their/they're</i>. I found no published source for the poem, so it is probably the OP's own.</p></div>''')
H.append('''<nav class="toc card"><div class="label">Contents</div>
<a href="#post">1. The post and the thread</a><a href="#image">2. The image, with an interactive overlay</a><a href="#transcription">3. Transcription</a>
<a href="#reading">4. Interlinear reading</a><a href="#key">5. Key: sign → sound</a><a href="#key2">6. Key: sound → sign</a>
<a href="#tools">7. Decoder and encoder</a><a href="#how">8. How it was solved</a><a href="#stats">9. Statistics and controls</a>
<a href="#accent">10. Pronunciation notes</a><a href="#dead">11. Dead ends</a><a href="#open">12. Open questions</a>
<a href="#credits">13. Sources and credits</a><a href="#files">14. Files</a></nav>''')

# 1 post
p = thread['post']
H.append('<h2 id="post">1. The post and the thread</h2>')
H.append(f'''<p>Posted to r/codes on 5 May 2025 (00:11 UTC) as a single image post (<a href="https://i.redd.it/p74cen4bvuye1.jpeg">i.redd.it/p74cen4bvuye1.jpeg</a>). The post text:</p>
<blockquote>{esc(p["body"]).replace(chr(10), "<br>")}</blockquote>
<p class="small">The last line is ROT13 for &ldquo;i followed the rules&rdquo;. It answers AutoModerator's demand for context and is not part of the puzzle. The author's name, u/Dapper-Cry6283, survives only in the AutoModerator greeting; the account and both of its replies now show as [deleted]. The saved page marks those two replies as the OP's (<code>is-op</code>).</p>
<p>Comments (5 in the saved page; Reddit's count says 6, so one comment is missing, probably deleted or removed):</p>
<ul>
<li>{cl("t1_mqmj4ms", "AutoModerator")} (5 May 2025): the standard rules reminder, naming u/Dapper-Cry6283.</li>
<li>A user, since deleted ({cl("t1_mqvtfia", "comment")}, 6 May 2025), guessed &ldquo;a glyph -&gt; character mono-alphabetic substitution&rdquo; and suggested ways to make it stronger. The <b>OP replied</b> ({cl("t1_mqxesig", "6 May")}): <i>&ldquo;There are actually way more than 26 characters in the system i made but the phrase just happened to only have some of them.&rdquo;</i></li>
<li><a href="https://www.reddit.com/user/YefimShifrin/">u/YefimShifrin</a> ({cl("t1_ms2jvut", "13 May 2025")}) posted an &ldquo;alphabetic transcript&rdquo; (each sign replaced by a letter or digit) and asked <i>&ldquo;Is it phonetic?&rdquo;</i>. The <b>OP</b> answered {cl("t1_ms4pea3", "“Yes!”")}.</li>
</ul>
<p>No reading was posted, and the r/codes index still lists the post as unsolved.</p>''')

# 2 image
H.append('<h2 id="image">2. The image, with an interactive overlay</h2>')
H.append(f'''<p>The original image is 1160 × 804, digitally hand-drawn in black on white. The saved full-size file is byte-identical to the copy in the saved page. Hover over any sign to see its sound, the word it belongs to, and every other place the same sign is used (yellow).</p>
<div class="row"><span class="small">Labels:</span><button class="btn" data-lm="none">none</button><button class="btn" data-lm="ipa">sounds</button><button class="btn" data-lm="word">words</button></div>
<div id="ov"><img src="{IMG}" alt="Nine lines of hand-drawn Greek-letter-like signs" width="1160" height="804"></div>
<div id="ovinfo" class="small">Hover over a sign.</div>''')

# 3 transcription
H.append('<h2 id="transcription">3. Transcription</h2>')
H.append(f'''<p>137 signs in 36 words on 9 lines; the gaps between words are clear. I read every sign at 2–3× zoom. The sign boxes on the overlay come from connected components (dots over u̇, i, j merged with their letter) and match the reading exactly: 20, 15, 12, 11, 16, 18, 16, 13, 16 signs per line. Look-alike rendering:</p>
<pre>{esc(trans_txt)}</pre>
<p>The same as ASCII sign ids (used by the decoder below; each id is an arbitrary name for one sign):</p>
<pre>{esc(ids_txt)}</pre>
<p>Doubtful points, and how they turned out:</p>
<ul>
<li><b>Round c</b> (lines 1, 6, 9) and <b>angular &lt;</b> (lines 2, 4) were kept apart at first (ids <code>c</code>, <code>L</code>). Both turned out to be /eɪ/ (<i>cicada, complicated</i> / <i>unable, take, remain</i>), so they are one sign drawn two ways. u/YefimShifrin had already merged them.</li>
<li><b>Two kinds of tall stem.</b> The stem with a flag or bar on top (ꞇ: <i>like, flight, by</i>) is /aɪ/. The stem with a hooked, arrow-like top (ɼ: <i>remain, complicated, importantly, messy, screams</i>) is /m/. They are different signs.</li>
<li><b>Three barred circles</b> are three different signs: Θ with a full bar (line 5) = /aʊ/, ɵ with its bar sticking out to the right (line 6) = /æ/, and ⊖ with a short inner dash (line 7) = /ɔː/.</li>
<li><b>ϑꝛ</b> (looks like 9 joined to a small hook) is one sign, /ɹ/, in all five places. It is not ϑ followed by the ꝛ sign (/ɪ/).</li>
<li>The <b>dot</b> is a sign of its own (/ə/), used 8 times, sometimes at the start of a word (<i>unable</i>).</li>
</ul>
<p><b>Independent check:</b> u/YefimShifrin's alphabetic transcript ({cl("t1_ms2jvut", "comment")}) maps one-to-one onto mine. His 32 symbols match my 32 signs (with c and &lt; merged) with no conflicts. See <code>work/compare_yefim.py</code> and <code>results/yefimshifrin_map.json</code>.</p>''')

# 4 interlinear
H.append('<h2 id="reading">4. Interlinear reading</h2>')
H.append('<p>Each sign is cut from the image, with its look-alike name, its sound (blue) and the English word (green). Hover a sign to light up the same sign everywhere.</p>')
H.append('<div class="card">' + ''.join(inter) + '</div>')
H.append(f'<p>Sound by sound (IPA):</p><pre>{esc(ipa_txt)}</pre>')

# 5 key
H.append('<h2 id="key">5. Key: sign → sound</h2>')
H.append('<p>All 32 signs, most frequent first. “Spelled” is a plain-English hint for the sound.</p>')
H.append('<div style="overflow-x:auto"><table><tr><th>sign</th><th>look-alike</th><th>id</th><th>sound</th><th>spelled</th><th class="num">n</th><th>used in</th><th>description</th></tr>' + ''.join(key_rows) + '</table></div>')

# 6 key2
H.append('<h2 id="key2">6. Key: sound → sign</h2>')
H.append('<p>English sounds in rough phonetic order. Grey rows are sounds that never occur in this message; the OP said the full system has more signs than these.</p>')
H.append('<table>' + ''.join(snd_rows) + '</table>')

# 7 tools
H.append('<h2 id="tools">7. Decoder and encoder</h2>')
H.append('''<div class="card"><h3 style="margin-top:0">Decoder: signs → sounds → words</h3>
<p class="small">Type sign ids (see the key table; spaces between words) or click signs on the palette. Each word shows its sounds and any English word with that pronunciation from a built-in list of the 3,000 most common words (CMUdict, converted to the writer's sound set).</p>
<div class="pal" id="pal"></div>
<div class="row"><button class="btn" id="decspace">space</button><button class="btn" id="decclear">clear</button><button class="btn" id="decpoem">load the message</button></div>
<textarea id="decin" spellcheck="false">aTK fzKcJDS mzp mwx mYdS</textarea>
<div class="out" id="decout"></div></div>''')
H.append('''<div class="card"><h3 style="margin-top:0">Encoder: English → signs</h3>
<p class="small">Words are looked up in the same 3,000-word list (with the poem's own spellings). Pronunciations are non-rhotic like the writer's: <i>car</i> has no /ɹ/. You can also type a pronunciation between slashes, e.g. <code>/kæt/</code>. Sounds with no known sign show in red brackets.</p>
<textarea id="encin" spellcheck="false">the words remain</textarea>
<div class="out" id="encout"></div>
<div class="small">ids: <span class="mono" id="encids"></span></div></div>''')

# 8 how
H.append('<h2 id="how">8. How it was solved</h2>')
H.append(f'''<ol>
<li><b>Thread hints.</b> The OP said the code is in English, that the system has more than 26 characters, and that it is phonetic. So the usual letter solvers do not apply. Each sign should stand for one sound.</li>
<li><b>Letter substitution checked anyway</b> (section 11): no readable text. The real text scored only a little above shuffled controls.</li>
<li><b>Phoneme word solver.</b> I built a pronouncing dictionary from <a href="https://github.com/cmusphinx/cmudict">CMUdict</a>: the top 80,000 words in Peter Norvig's <a href="https://norvig.com/ngrams/count_1w.txt">count_1w</a>, stress dropped, schwa kept apart from /ʌ/, the AA/AO vowels merged, and variants for reduced vowels and for /ɝ/ written as schwa + r. Simulated annealing searched sign → phoneme keys. The score was the sum of log₁₀ word frequencies, with a floor of −11 for words not in the dictionary and a penalty of 2 for each pair of signs sharing a phoneme (<code>work/solve.py</code>, <code>work/phon_dict.py</code>). The best of 16 <b>blind</b> restarts (no fixed signs) scored {real_b["score"]}, with 31 of 36 words in the dictionary, and {n_blind_right} words already right:
<blockquote class="small">{"<br>".join(blind_lines)}</blockquote></li>
<li><b>Cribs from the blind run.</b> I fixed the signs of <i>to go to the trees</i> (x=t, Ɨ=uː, γ=g, Ω=oʊ, λ=ð, ·=ə, ϑ=ɹ, ψ=i, Σ=z), plus β=b from line 8 (<i>βψ</i> = “be”), and annealed again. The best of 8 restarts ({fix1[0]["score"]}, {fix1[0]["matched"]}/36) added <i>like cicadas with</i>, <i>to take</i>, <i>the words remain</i>, <i>grounded drowned by</i>, <i>complicated and</i>, <i>to be heard</i> and <i>so the cicada screams</i>.</li>
<li><b>Hand completion by context.</b>
<ul><li>Line 1, <i>like cicadas with w?t w?ŋz</i>: cicadas have wet wings when they first come out. So δ = /ŋ/, and line 8 <i>μOu̇xψδ</i> is <i>wanting</i> (to be heard).</li>
<li>Line 2: <i>unable to take flight</i> (ʒ = /f/). Line 5: <i>grounded, drowned by fear</i> (ʒi: i = the <i>ear</i> vowel /ɪə/).</li>
<li>Line 7: <i>but importantly</i> (⊖ = /ɔː/), then <i>λe λe</i> = /ðɛə ðɛə/, <i>there, there</i>.</li>
<li>Line 6: <i>complicated and messy</i>. The w sign is /ɛ/ in <i>wet</i> and /ɜː/ in <i>words</i> and <i>heard</i>, so <i>mercy</i> is also possible here.</li></ul></li>
<li><b>Check.</b> One key now reads all 36 words, and every sign has a single sound (c/&lt; aside, which is one sign). 32 of 36 words equal a CMUdict pronunciation of their reading (<code>work/check_cmu.py</code>); the other four are in the next section.</li>
</ol>''')

# 9 stats
H.append('<h2 id="stats">9. Statistics and controls</h2>')
H.append(f'''<p>137 signs, 32 sign types (33 before merging c/&lt;), 36 words. Word lengths: {", ".join(f"{k}:{v}" for k, v in sorted(wl.items()))}. The repeated words were the obvious entry points: xƗ ×4 (<i>to</i>), λ· ×3 (<i>the</i>), λe ×2 (<i>there</i>), and fꝛKc⌋· inside fꝛKc⌋·Σ (<i>cicada</i> / <i>cicadas</i>).</p>
<div style="display:flex;gap:30px;flex-wrap:wrap;align-items:flex-start">
<table><tr><th>sign</th><th></th><th class="num">n</th><th class="num">share</th><th>sound</th></tr>{freq_rows}</table>
<div style="flex:1;min-width:320px">
<h3 style="margin-top:0">Solver calibration (<code>work/controls.py</code>, 200,000 annealing steps per restart)</h3>
<table>
<tr><th>text</th><th class="num">restarts</th><th class="num">best score</th><th class="num">words in dictionary</th></tr>
<tr><td>real message</td><td class="num">16</td><td class="num">{real_b["score"]}</td><td class="num">{real_b["matched"]}/36</td></tr>
<tr><td>20 shuffled controls (same signs, same word lengths, positions shuffled)</td><td class="num">4 each</td><td class="num">{shuf_scores[0]} … {shuf_scores[-1]}</td><td class="num">{shuf_match[0]}–{shuf_match[-1]}/36</td></tr>
{"".join(f'<tr><td>planted English #{i+1} (my own sentence, CMUdict phonemes, random signs)</td><td class="num">8</td><td class="num">{b["score"]}</td><td class="num">{b["matched"]}/{b["nwords"]}</td></tr>' for i, b in enumerate(plant_b))}
</table>
<p class="small">The real message beats the best of 20 shuffled controls by {real_b["score"] - shuf_scores[-1]:.0f} log₁₀ units, and the solver recovers planted phonetic English almost word for word. The message falls short of the planted texts because the writer's sound choices are not CMUdict's (next section). The final key itself scores lower than the blind optimum on this objective (−196.6, 27/36 with w=/ɜː/; <code>work/score_final.py</code>). The objective gives each sign one ARPAbet symbol, so it cannot represent the signs for /ɪə/, /ɛə/ and /ɔː/ (CMUdict writes them as vowel + R), and it penalises the two drawn forms of /eɪ/. The proof is the reading: one key, 36 words, grammatical English.</p>
</div></div>''')

# 10 accent
H.append('<h2 id="accent">10. Pronunciation notes</h2>')
H.append(f'''<p>The spelling is by ear, so it shows how the writer speaks:</p>
<ul>
<li><b>Non-rhotic:</b> there is no /ɹ/ after a vowel. <i>Fear</i> is f + /ɪə/, <i>there</i> is ð + /ɛə/, and <i>importantly</i> has /ɔː/ with no r. <i>Words, heard, mercy</i> use the same sign as the vowel of <i>wet</i>. Speech like this is typical of England, Australia or New Zealand.</li>
<li><b>/i/ before ŋ:</b> <i>wings</i> and <i>wanting</i> use ψ (the vowel of <i>be, trees</i>), not ꝛ (the vowel of <i>with</i>).</li>
<li><b>/ə/ and /ʌ/ share the dot:</b> <i>the, but, cicada</i> and the <i>un-</i> of <i>unable</i>.</li>
<li><i>Unable</i> ends -b-Ω-l (“-bowl”), <i>remain</i> starts ɹ-ψ (“ree-”), and <i>importantly</i> is written without its second t (/ɪmpɔːtɪnli/), as it is often said.</li>
</ul>
<p>The four words that differ from every CMUdict pronunciation:</p>
<table><tr><th>word</th><th>as written</th><th>CMUdict</th></tr>{cmu_rows}</table>''')

# 11 dead ends
H.append('<h2 id="dead">11. Dead ends</h2>')
H.append(f'''<ul>
<li><b>Mono-alphabetic letter substitution</b> (the deleted commenter's guess): annealing with Norvig word frequencies (<code>work/letter_deadend.py</code>). The real text's best was {letter["real"][0]} with {letter["real"][1]}/36 tokens forming dictionary “words”. Five shuffled controls scored {min(v[0] for k, v in letter.items() if k != "real")} to {max(v[0] for k, v in letter.items() if k != "real")} with {min(v[1] for k, v in letter.items() if k != "real")}–{max(v[1] for k, v in letter.items() if k != "real")}/36. The output was not readable text, and the gap over the controls was a third of the phoneme model's.</li>
<li><b>Reading the Greek letters at face value</b> (μ = m, β = b, γ = g, δ = d, π = p, Σ = s, Θ = th) partly works (β, γ and Σ do mean b, g and z), but most of the signs are arbitrary: μ = /w/, δ = /ŋ/, π = /θ/, f = /s/, x = /t/, ʒ = /f/, λ = /ð/.</li>
<li>First manual guesses that failed: ⌋ = /ɹ/ (it is /d/; <i>J9QUJ</i> = /dɹaʊnd/ <i>drowned</i>), and <i>jw⌋</i> = <i>young</i> or <i>your</i> (it is <i>heard</i>).</li>
</ul>''')

# 12 open
H.append('<h2 id="open">12. Open questions</h2>')
H.append('''<ul>
<li><b>messy</b> or <b>mercy</b> in line 6? The writer has a single sign for /ɛ/ and /ɜː/. <i>Complicated and messy</i> reads more naturally.</li>
<li><b>there, there</b> could also be <i>their</i> or <i>they're</i>. They sound the same.</li>
<li>Whether Ɨ in <i>to</i> means /uː/ or /ʊ/: it occurs only in that word.</li>
<li>The rest of the alphabet (sh, ch, j, v, y, the vowel of <i>book</i>, oi, …) is not in this message.</li>
<li>Source of the poem: web searches for its lines found nothing, so it is probably the OP's own. The OP's &ldquo;pretty easy way&rdquo; to solve it was never explained.</li>
</ul>''')

# 13 credits
H.append('<h2 id="credits">13. Sources and credits</h2>')
H.append(f'''<ul>
<li><b>Puzzle and poem:</b> u/Dapper-Cry6283 (account deleted), <a href="https://www.reddit.com/r/codes/comments/1keyead/this_is_my_first_time_making_what_i_would_call_a/">https://www.reddit.com/r/codes/comments/1keyead/this_is_my_first_time_making_what_i_would_call_a/</a>, 5 May 2025; image <a href="https://i.redd.it/p74cen4bvuye1.jpeg">https://i.redd.it/p74cen4bvuye1.jpeg</a>. The OP's hints: &ldquo;more than 26 characters&rdquo; ({cl("t1_mqxesig", "6 May 2025")}) and &ldquo;Yes!&rdquo; to “phonetic” ({cl("t1_ms4pea3", "13 May 2025")}).</li>
<li><b>u/YefimShifrin</b> (<a href="https://www.reddit.com/user/YefimShifrin/">profile</a>): the alphabetic transcript and the key question “Is it phonetic?” ({cl("t1_ms2jvut", "comment, 13 May 2025")}).</li>
<li>A deleted user: the mono-alphabetic guess and tips on strengthening the code ({cl("t1_mqvtfia", "comment, 6 May 2025")}).</li>
<li><b>Solution</b> (reading, full key, pronunciation analysis): this report, 2026-12-26. No reading had been posted before.</li>
<li>Data: CMU Pronouncing Dictionary (<a href="https://github.com/cmusphinx/cmudict">github.com/cmusphinx/cmudict</a>); Peter Norvig's word counts (<a href="https://norvig.com/ngrams/">norvig.com/ngrams</a>).</li>
<li>Thread source: the user's browser-saved copy of the page (5 comments). The Arctic Shift API answered &ldquo;Technical difficulties&rdquo; and the Wayback Machine was &ldquo;temporarily offline&rdquo; on 2026-12-26, so the sixth comment could not be checked.</li>
</ul>''')

# 14 files
H.append('<h2 id="files">14. Files</h2>')
H.append('''<ul class="small">
<li><code>src/reddit/p74cen4bvuye1.jpg</code>: the original image. <code>src/reddit/thread.json</code>: post and comments extracted from the saved page.</li>
<li><code>work/transcription.py</code>: the transcription (sign ids, look-alikes, descriptions). <code>work/key.py</code>: key and English reading.</li>
<li><code>work/solve.py</code>, <code>work/phon_dict.py</code>, <code>work/show.py</code>: phoneme word solver. <code>work/controls.py</code>, <code>work/blind_best.py</code>: calibration. <code>work/letter_deadend.py</code>: letter-substitution test. <code>work/check_cmu.py</code>, <code>work/score_final.py</code>: checks. <code>work/compare_yefim.py</code>: comparison with u/YefimShifrin's transcript.</li>
<li><code>work/boxes.py</code> → <code>results/boxes.json</code> (sign boxes) and <code>img/glyph_sheet.png</code> + <code>results/sheet.json</code> (masked cut-outs of every sign, used for all sign pictures on this page); <code>work/build_lexicon.py</code> → <code>results/lexicon.json</code> (encoder word list); <code>work/extract_thread.py</code>; <code>work/build_report.py</code> builds this page.</li>
<li><code>results/</code>: solver outputs (<code>sa_try2.json</code> blind, <code>sa_fix1.json</code> crib-fixed, <code>blind_best.json</code>, <code>controls.json</code>, <code>letter_deadend.json</code>, <code>cmu_check.json</code>, <code>yefimshifrin_map.json</code>).</li>
</ul>''')
H.append('<script>' + JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False, separators=(',', ':'))) + '</script></main></body></html>')
open(os.path.join(ROOT, 'index.html'), 'w').write('\n'.join(H))
print('wrote index.html', sum(len(x) for x in H) // 1024, 'KB')
