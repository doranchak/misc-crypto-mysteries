#!/usr/bin/env python3
"""Build index.html for r/codes 1apxnyd (u/reimatau5, 13 Feb 2024):
"please help to decipher this suicide note".

Result: a home-made one-glyph-per-letter alphabet over ROMANIAN text (diacritics
partly kept: a/ă/â-î, t/ț have their own glyphs; s and ș share one).  Solved in the
thread by u/YefimShifrin with AZdecrypt; this page re-reads every glyph from the
photo, fixes five spots in the 2024 transcript, restores the diacritics, and
translates.

Inputs:  work/classes.txt     glyph-class transcription (u/YefimShifrin's labels, corrected)
         work/manual_cuts.txt hand-read glyph x-ranges -> work/build_boxes.py -> work/glyph_boxes.json
Outputs: index.html, decrypt.txt, key.json, transcription.json, transcription.txt, img/glyphs/*.png

    python3 work/build_boxes.py --snap && python3 build_report.py
"""
import html, json, os
from collections import Counter
from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
IMG = 'source/dfv73tvrqdic1.jpg'
POST = 'https://www.reddit.com/r/codes/comments/1apxnyd/please_help_to_decipher_this_suicide_note/'
def C(cid): return f'https://www.reddit.com/r/codes/comments/1apxnyd/comment/{cid}/'

# glyph class (u/YefimShifrin's labels: letters in order of first appearance) -> plaintext
KEY = dict(a='l', b='a', c='m', d='o', e='e', f='n', g='t', h='u', i='p', j='r', k='i', l='v', m='c', n='ă',
           o='d', p='z', q='g', r='s/ș', s='î/â', t='j', u='f', v='b', w='ț')
OK = {k: set(v.split('/')) for k, v in KEY.items()}
DESC = {
    'a': 'hook shaped like a numeral 2',
    'b': 'triangle Δ',
    'c': 'X with a bar across the top',
    'd': 'Ω-like loop on two short feet',
    'e': 'angle ∠ with two dots (a colon) inside or after it',
    'f': 'Z',
    'g': 'parallelogram ▱ (often left open on one side)',
    'h': 'loop standing on a long horizontal stroke',
    'i': 'three short uprights on a hooked baseline',
    'j': 'U with a tall right-hand stem (like Ч)',
    'k': 'Θ: circle or oval with a horizontal bar',
    'l': 'Λ (inverted V)',
    'm': 'diamond ◇, often with a small tail',
    'n': 'triangle with a dot inside (a + breve)',
    'o': 'Z whose foot curls into a loop (like ʒ)',
    'p': 'ш standing on a long underline',
    'q': 'И-like pair of slanted strokes',
    'r': '⊙: circle with a dot inside',
    's': 'triangle with a cross or stroke inside (a + circumflex)',
    't': 'Π with a roof bar and an inner stroke',
    'u': 'angle ∠ with ONE dot (e has two)',
    'v': 'S-shape',
    'w': 'parallelogram with an extra bar (t + comma)',
}
SAMPLE = dict(a=(9, 9), b=(3, 19), c=(10, 3), d=(1, 3), e=(4, 20), f=(4, 23), g=(2, 8), h=(7, 4), i=(6, 4),
              j=(1, 20), k=(4, 26), l=(3, 3), m=(4, 16), n=(7, 9), o=(15, 0), p=(5, 14), q=(2, 18), r=(4, 14),
              s=(3, 0), t=(15, 17), u=(6, 1), v=(8, 3), w=(10, 13))

# Romanian reading, line by line, exactly as written (joined words, punctuation, line-end hyphen)
RO = [
    'la momentul potrivit, orice om te',
    'va trăda, teva dezamăgi, instinctiv',
    'își vor alege propriul avantaj,',
    'propria piele, așa că, de ce nu ai',
    'face la fel? cum a zis remus:',
    '„fii pervers cu toată lumea,',
    'dar nu te arăta.“ ca să nu mai',
    'vorbim de situația „câștigăto-',
    '-rului (la loterie)“ care află că',
    'are mult mai mulți prieteni',
    'și mult mai multe neamuri',
    'decât a crezut vreodată...',
    'folosește-te de oameni,',
    'adu-le plus-valoare înviață,',
    'dar scopul și avantajul',
    'meu este primordial!!!',
]
GLOSS = [
    'at the right moment, anyone [will]',
    'betray you, will let you down, instinctively',
    'they will choose their own advantage,',
    'their own skin, so, why wouldn’t you',
    'do the same? as Remus said:',
    '“be devious with everyone,',
    'but don’t let it show.” not to',
    'mention the situation of the “win-',
    '-ner (of the lottery)” who finds out',
    'he has many more friends',
    'and many more relatives',
    'than he ever thought...',
    'use people,',
    'bring them added value in life,',
    'but my goal and my',
    'advantage is paramount!!!',
]
RO_TEXT = ('La momentul potrivit, orice om te va trăda, te va dezamăgi, instinctiv își vor alege propriul avantaj, '
           'propria piele, așa că, de ce nu ai face la fel? Cum a zis Remus: „Fii pervers cu toată lumea, dar nu te '
           'arăta.“ Ca să nu mai vorbim de situația „câștigătorului (la loterie)“, care află că are mult mai mulți '
           'prieteni și mult mai multe neamuri decât a crezut vreodată... Folosește-te de oameni, adu-le plus-valoare '
           'în viață, dar scopul și avantajul meu este primordial!!!')
EN_TEXT = ('At the right moment, anyone will betray you, will let you down; instinctively they will choose their own '
           'advantage, their own skin. So why wouldn’t you do the same? As Remus said: “Be devious [literally: '
           'perverse] with everyone, but don’t let it show.” Not to mention the situation of the “winner (of the '
           'lottery)”, who finds out he has many more friends and many more relatives than he ever thought... Use '
           'people, bring them added value in life, but my goal and my advantage come first!!!')
HEAD_EN = '„If they can’t handle you at your worst, They don’t deserve you at your best.“'
HEAD_RO = '„Uneori,a fi perfid este egal cu a fi mai inteligent“'
HEAD_RO_EN = '“Sometimes, being treacherous is the same as being more intelligent.”'

cls = open(os.path.join(HERE, 'work', 'classes.txt'), encoding='utf-8').read().strip('\n').split('\n')
B = json.load(open(os.path.join(HERE, 'work', 'glyph_boxes.json'), encoding='utf-8'))

# ---------------------------------------------------------------- verify transcription == Romanian reading
def letters_ro(s): return [c for c in s if c.isalpha()]
for ln in range(16):
    g = [b for b in B if b['line'] == ln + 1 and b['cls'].isalpha()]
    r = letters_ro(RO[ln])
    assert len(g) == len(r), (ln + 1, len(g), len(r))
    for b, ch in zip(g, r):
        assert ch in OK[b['cls']], (ln + 1, b['cls'], ch)
        b['plain'] = ch
for b in B:
    b.setdefault('plain', b['cls'])
counts = Counter(b['cls'] for b in B if b['cls'].isalpha())
NG = sum(counts.values())

# ---------------------------------------------------------------- glyph crops for the key / encoder
src = ImageEnhance.Contrast(Image.open(os.path.join(HERE, IMG)).convert('RGB')).enhance(1.25)
os.makedirs(os.path.join(HERE, 'img', 'glyphs'), exist_ok=True)
for c, (ln, idx) in SAMPLE.items():
    b = next(x for x in B if x['line'] == ln and x['idx'] == idx)
    assert b['cls'] == c, (c, b)
    t = src.crop((b['x0'] - 1, b['y0'] + 1, b['x1'] + 1, b['y1'] - 1))
    t = t.resize((t.width * 3, t.height * 3), Image.LANCZOS)
    t.save(os.path.join(HERE, 'img', 'glyphs', f'{c}.png'))

# ---------------------------------------------------------------- data files
json.dump({'labels': 'u/YefimShifrin 2024 labels: a, b, c ... in order of first appearance',
           'key': KEY, 'description': DESC, 'count': dict(sorted(counts.items())),
           'plain_to_glyph': {p: c for c, v in KEY.items() for p in v.split('/')},
           'not_attested': ['h', 'k', 'q', 'w', 'x', 'y']},
          open(os.path.join(HERE, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(B, open(os.path.join(HERE, 'transcription.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
with open(os.path.join(HERE, 'transcription.txt'), 'w', encoding='utf-8') as f:
    f.write('# Glyph-class transcription (labels a-w, see key.json); one line per line of the note\n')
    f.write('\n'.join(cls) + '\n')
with open(os.path.join(HERE, 'decrypt.txt'), 'w', encoding='utf-8') as f:
    f.write('Plain header lines (not enciphered)\n')
    f.write(HEAD_EN + '\n' + HEAD_RO + '\n  = ' + HEAD_RO_EN + '\n\n')
    f.write('Deciphered, line by line (Romanian as written | English gloss)\n')
    for i in range(16):
        f.write(f'{i+1:2d}  {RO[i]:<38} | {GLOSS[i]}\n')
    f.write('\nRomanian, normalised\n' + RO_TEXT + '\n\nEnglish\n' + EN_TEXT + '\n')

# ---------------------------------------------------------------- HTML pieces
def glyph_img(c, h=34):
    return f'<img class="g" src="img/glyphs/{c}.png" alt="glyph {c}" style="height:{h}px">'

key_rows = []
for c in sorted(KEY, key=lambda k: KEY[k]):
    key_rows.append(f'<tr data-cls="{c}"><td class="pl">{E(KEY[c])}</td><td>{glyph_img(c)}</td>'
                    f'<td><code>{c}</code></td><td>{E(DESC[c])}</td><td class="n">{counts[c]}</td></tr>')

line_rows = []
for i in range(16):
    line_rows.append(f'<tr><td class="n">{i+1}</td><td><code>{E(cls[i])}</code></td>'
                     f'<td class="ro">{E(RO[i])}</td><td>{E(GLOSS[i])}</td></tr>')

DIFFS = [
    ('4', 'fd bk', 'no ai', 'fh bk', 'nu ai',
     'The second glyph of the word is the loop on a long stroke (u), the same glyph as in “nu” on line 7. '
     '“De ce nu ai face la fel?” is the normal phrase.'),
    ('4', 'mn', 'ca', 'mn,', 'că,', 'A comma follows “că”.'),
    ('5', 'mfc', 'cnm', 'mhc', 'cum', 'The middle glyph is the u loop. The slanted stroke above it is a descender from line 4.'),
    ('7', 'bjnqb', 'araga', 'bjngb.', 'arăta.',
     'The fourth glyph is the parallelogram t, not the И-like g. A full stop sits before the closing quote.'),
    ('10', 'bjej', 'arer', 'bje', 'are',
     'Three glyphs: the triangle, a hasty r (its U merges into the triangle’s base, leaving only the stem), and e. '
     'A short mid-height dash between r and e was read as a fourth glyph. It is either part of the r or a stray stroke, '
     'since “arer” is not a word.'),
    ('16', 'urgu', 'fstf', 'erge', 'este',
     'e and f are both angles: e has two dots, f has one. In the first angle of the word the upper dot is faint, and '
     'the last angle clearly has two dots.'),
]
diff_rows = ''.join(f'<tr><td class="n">{a}</td><td><code>{E(b)}</code> → {E(c)}</td>'
                    f'<td><code>{E(d)}</code> → <b>{E(e)}</b></td><td>{E(f)}</td></tr>' for a, b, c, d, e, f in DIFFS)

# visualizer data: glyph boxes
VIS = [{'l': b['line'], 'c': b['cls'], 'p': b['plain'], 'x': b['x0'], 'y': b['y0'], 'w': b['x1'] - b['x0'],
        'h': b['y1'] - b['y0']} for b in B if b['cls'].isalpha()]
P2C = {p: c for c, v in KEY.items() for p in v.split('/')}

CSS = r'''
:root{--ink:#1d2433;--mut:#5b6474;--acc:#9b2c2c;--bg:#fbfaf7;--card:#fff;--line:#e3dfd6}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}
main{max-width:1060px;margin:0 auto;padding:28px 22px 80px}h1{font-size:1.75rem;line-height:1.25;margin:.2em 0 .3em}
h2{font-size:1.3rem;margin:2.2em 0 .6em;padding-top:.4em;border-top:1px solid var(--line)}h3{font-size:1.05rem;margin:1.4em 0 .4em}
.sub{color:var(--mut);margin:0 0 1em}.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:14px 0}
.note{background:#f4f1ea;border-left:4px solid #b9a77a;padding:10px 14px;border-radius:6px;margin:14px 0;font-size:.95rem}
.verdict{border-left:4px solid #2f7a4a;background:#eef7f0}
table{border-collapse:collapse;width:100%;font-size:.93rem}th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:middle}
th{background:#f3f0e8;font-weight:600}td.n{text-align:right;color:var(--mut);width:3em}td.pl{font-size:1.25rem;font-weight:700;width:3.5em}
td.ro{font-family:Georgia,serif}code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.9em;background:#f3f0e8;padding:0 3px;border-radius:3px}
.toc ol{margin:.3em 0 0 1.2em;padding:0}.toc li{margin:.15em 0}
blockquote{margin:.6em 0;padding:.6em 1em;background:#fff;border-left:4px solid var(--acc);font-family:Georgia,serif;font-size:1.05rem}
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:800px){.two{grid-template-columns:1fr}}
#vis{position:relative;max-width:700px}#vis svg{width:100%;height:auto;display:block;border-radius:8px;border:1px solid var(--line)}
#vis rect{fill:transparent;stroke:#1f5fbf;stroke-width:.8;cursor:pointer}#vis rect.hot{fill:rgba(255,200,0,.35);stroke:#c26b00;stroke-width:1.4}
#vis rect.sel{fill:rgba(215,40,40,.28);stroke:#c02020;stroke-width:1.4}#vis.nob rect{stroke:transparent}
#vis text{font:700 8.5px sans-serif;fill:#c02020;paint-order:stroke;stroke:#fff;stroke-width:2.6px;pointer-events:none}#vis.nol text{display:none}
.ctl{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:8px 0}.ctl label{font-size:.92rem}
#tip{min-height:1.6em;font-size:.95rem;color:var(--mut)}
#keytab tr{cursor:pointer}#keytab tr.on td{background:#fde9e9}img.g{vertical-align:middle;image-rendering:auto;border:1px solid #eee;border-radius:3px;background:#fff}
textarea{width:100%;font:15px/1.4 ui-monospace,Menlo,monospace;padding:8px;border:1px solid var(--line);border-radius:6px}
#encout{min-height:44px;padding:8px;background:#fff;border:1px solid var(--line);border-radius:6px;line-height:44px}
#encout .sp{display:inline-block;width:14px}#encout .unk{display:inline-block;padding:0 4px;color:#b00;border:1px dashed #b00;border-radius:3px;line-height:1.4}
#encout .pun{font:20px Georgia,serif;padding:0 2px}.out{white-space:pre-wrap;background:#fff;border:1px solid var(--line);border-radius:6px;padding:8px;font-family:Georgia,serif;min-height:2em}
.small{font-size:.88rem;color:var(--mut)}a{color:#1f5fbf}
'''

JS = r'''
const VIS = %VIS%, KEY = %KEY%, P2C = %P2C%;
const svg = document.getElementById('vsvg'), tip = document.getElementById('tip'), vis = document.getElementById('vis');
const NS = 'http://www.w3.org/2000/svg';
VIS.forEach((g, i) => {
  const r = document.createElementNS(NS, 'rect');
  r.setAttribute('x', g.x); r.setAttribute('y', g.y); r.setAttribute('width', g.w); r.setAttribute('height', g.h);
  r.dataset.c = g.c; r.dataset.i = i; svg.appendChild(r);
  const t = document.createElementNS(NS, 'text');
  t.setAttribute('x', g.x + g.w / 2); t.setAttribute('y', g.y + 6); t.setAttribute('text-anchor', 'middle');
  t.textContent = g.p; svg.appendChild(t);
  r.addEventListener('mouseenter', () => { r.classList.add('hot');
    tip.textContent = `line ${g.l}: glyph class “${g.c}” = ${KEY[g.c]}   (${countOf(g.c)} in the note)`; });
  r.addEventListener('mouseleave', () => r.classList.remove('hot'));
  r.addEventListener('click', () => select(g.c));
});
function countOf(c) { return VIS.filter(g => g.c === c).length; }
document.getElementById('showL').addEventListener('change', e => vis.classList.toggle('nol', !e.target.checked));
document.getElementById('showB').addEventListener('change', e => vis.classList.toggle('nob', !e.target.checked));
let cur = null;
function select(c) {
  cur = (cur === c) ? null : c;
  svg.querySelectorAll('rect').forEach(r => r.classList.toggle('sel', r.dataset.c === cur));
  document.querySelectorAll('#keytab tr[data-cls]').forEach(tr => tr.classList.toggle('on', tr.dataset.cls === cur));
  tip.textContent = cur ? `all ${countOf(cur)} glyphs of class “${cur}” = ${KEY[cur]} are marked; click again to clear` : '';
}
document.querySelectorAll('#keytab tr[data-cls]').forEach(tr => tr.addEventListener('click', () => {
  select(tr.dataset.cls); document.getElementById('vis').scrollIntoView({behavior: 'smooth', block: 'center'}); }));

// encoder: Romanian -> glyphs
function norm(s) { return s.toLowerCase().replace(/ş/g, 'ș').replace(/ţ/g, 'ț'); }
function encode() {
  const s = norm(document.getElementById('encin').value), out = document.getElementById('encout'), cl = [];
  out.innerHTML = '';
  for (const ch of s) {
    if (P2C[ch]) {
      const im = document.createElement('img'); im.src = 'img/glyphs/' + P2C[ch] + '.png'; im.className = 'g';
      im.style.height = '34px'; im.title = ch + ' = class ' + P2C[ch]; out.appendChild(im); cl.push(P2C[ch]);
    } else if (/\s/.test(ch)) {
      const sp = document.createElement('span'); sp.className = 'sp'; out.appendChild(sp); cl.push(ch === '\n' ? '\n' : ' ');
    } else if (/[a-zà-ž]/.test(ch)) {
      const u = document.createElement('span'); u.className = 'unk'; u.textContent = ch;
      u.title = 'no glyph for this letter appears in the note'; out.appendChild(u); cl.push('?');
    } else {
      const p = document.createElement('span'); p.className = 'pun'; p.textContent = ch; out.appendChild(p); cl.push(ch);
    }
  }
  document.getElementById('enccls').textContent = cl.join('');
}
document.getElementById('encin').addEventListener('input', encode); encode();
// decoder: class letters -> Romanian
const C2P = {}; for (const k in KEY) C2P[k] = KEY[k].split('/')[0];
function decode() {
  const s = document.getElementById('decin').value;
  document.getElementById('decout').textContent = [...s].map(ch => C2P[ch] !== undefined ? C2P[ch] : ch).join('');
}
document.getElementById('decin').addEventListener('input', decode); decode();
'''.replace('%VIS%', json.dumps(VIS, ensure_ascii=False)).replace('%KEY%', json.dumps(KEY, ensure_ascii=False)).replace(
    '%P2C%', json.dumps(P2C, ensure_ascii=False))

HTML = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romanian suicide-note glyph cipher (r/codes 1apxnyd)</title>
<style>{CSS}</style></head><body><main>
<h1>Romanian suicide-note glyph cipher (r/codes 1apxnyd)</h1>
<p class="sub">Posted by <a href="https://www.reddit.com/user/reimatau5/">u/reimatau5</a> on 13 February 2024 as
<a href="{POST}">“please help to decipher this suicide note”</a>. Solved in the thread the same day by
<a href="https://www.reddit.com/user/YefimShifrin/">u/YefimShifrin</a>. This page confirms that solution, re-reads every glyph and fixes five spots.</p>

<div class="note"><b>Note.</b> This is the last message of a real person who died by suicide. The text is shown here because the note was
posted publicly and the solution is already public. Personal details that the poster relayed about the writer are left out.
If you are struggling, help is available. In Romania, the TelVerde Antisuicid line is <b>0800 801 200</b> (free, evenings and nights),
and the emergency number is <b>112</b>. In the US, call or text <b>988</b>. Lines for other countries are listed at
<a href="https://findahelpline.com/">findahelpline.com</a>.</div>

<div class="card verdict"><b>Verdict: solved and confirmed.</b> The cipher is a home-made alphabet with one invented glyph per letter
(a simple substitution). The language is <b>Romanian</b>. There are 23 glyph classes and {NG} glyphs on 16 lines. Romanian’s extra
letters are partly kept: <b>ă</b> is the a-triangle with a dot, <b>â/î</b> share the a-triangle with a cross, and <b>ț</b> is the
t-parallelogram with an extra bar, but <b>s</b> and <b>ș</b> share one glyph. Every glyph class is used consistently across the note.
The 2024 reading holds, with five glyph corrections and two missed punctuation marks (<a href="#diffs">§6</a>).</div>

<nav class="card toc"><b>Contents</b><ol>
<li><a href="#result">Plaintext and translation</a></li>
<li><a href="#note">The note and its two plain header lines</a></li>
<li><a href="#visual">Interactive visualizer</a></li>
<li><a href="#key">The key (glyph table)</a></li>
<li><a href="#trans">Transcription, line by line</a></li>
<li><a href="#diffs">Corrections to the 2024 transcript</a></li>
<li><a href="#solve">How it was solved</a></li>
<li><a href="#notes">Notes on the text</a></li>
<li><a href="#tool">Encoder / decoder</a></li>
<li><a href="#files">Files and method</a></li>
<li><a href="#sources">Sources and credits</a></li>
</ol></nav>

<h2 id="result">1. Plaintext and translation</h2>
<div class="two">
<div><h3>Romanian (diacritics restored, normal spacing)</h3><blockquote lang="ro">{E(RO_TEXT)}</blockquote></div>
<div><h3>English</h3><blockquote>{E(EN_TEXT)}</blockquote></div>
</div>
<p class="small">Grammar is kept as written: “orice om … își vor” switches from singular to plural, and “scopul și avantajul meu este”
has a singular verb. “Pervers” in Romanian means wicked or devious more often than sexual; “neamuri” means relatives or kin; “plus-valoare”
means added (surplus) value; “primordial” means paramount, of first importance.</p>

<h2 id="note">2. The note and its two plain header lines</h2>
<p>The photo shows a ruled notebook page. Two lines at the top are not enciphered. Below them are 16 lines of glyphs in blue ink.</p>
<ul>
<li>Black ink, English: <i>{E(HEAD_EN)}</i> This is a popular saying, a variant of a line often attributed (probably wrongly) to Marilyn Monroe.</li>
<li>Red ink, Romanian: <i lang="ro">{E(HEAD_RO)}</i> = <i>{E(HEAD_RO_EN)}</i></li>
</ul>
<p><a href="{IMG}"><img src="{IMG}" alt="Notebook page with an English and a Romanian line at the top and 16 lines of geometric glyphs below"
style="max-width:420px;width:100%;border-radius:8px;border:1px solid #ddd"></a><br><span class="small">Source image
<code>i.redd.it/dfv73tvrqdic1.jpeg</code> (843 × 1124 px), from the post. Click to enlarge.</span></p>

<h2 id="visual">3. Interactive visualizer</h2>
<p>Each glyph has a box with its letter above it. Hover over a box to see its class. Click a box, or a row of the key table, to mark
every glyph of that class. The boxes were placed by hand from zoomed views and are accurate to a few pixels.</p>
<div class="ctl"><label><input type="checkbox" id="showL" checked> show letters</label>
<label><input type="checkbox" id="showB" checked> show boxes</label></div>
<div id="tip"></div>
<div id="vis"><svg id="vsvg" viewBox="44 362 670 560" xmlns="http://www.w3.org/2000/svg">
<image href="{IMG}" x="0" y="0" width="843" height="1124"/></svg></div>

<h2 id="key">4. The key (glyph table)</h2>
<p>The labels <code>a</code>–<code>w</code> are the ones u/YefimShifrin used in his 2024 transcript: letters assigned in order of first
appearance (the first glyph is <code>a</code>, the next new glyph <code>b</code>, and so on). The sample image of each glyph is
cut from the photo. Rows are sorted by plaintext letter. Click a row to mark that class in the visualizer.</p>
<table id="keytab"><thead><tr><th>Plain</th><th>Glyph</th><th>Label</th><th>Shape</th><th>Count</th></tr></thead>
<tbody>{''.join(key_rows)}</tbody></table>
<p class="small">The letters h, k, q, w, x and y never occur, so their glyphs (if the writer had any) are unknown. Some design ideas are
visible: <b>n</b> is Z (an N turned on its side), <b>v</b> is Λ (an upside-down V), and <b>a</b> is a triangle (an A without its crossbar).
The diacritic letters are their base glyph plus a mark (ă, â/î, ț). <b>e</b> and <b>f</b> are the same angle with two dots and one dot.</p>

<h2 id="trans">5. Transcription, line by line</h2>
<table><thead><tr><th>#</th><th>Glyph classes</th><th>Romanian (as written)</th><th>English gloss</th></tr></thead>
<tbody>{''.join(line_rows)}</tbody></table>
<p class="small">“teva” (line 2) and “înviață” (line 14) are written as one word in the note (“te va”, “în viață”). Line 8 ends with a
hyphen and line 9 starts with one: “câștigăto-/-rului”. Punctuation and quote marks („ “) are written as ordinary punctuation, not enciphered.</p>

<h2 id="diffs">6. Corrections to the 2024 transcript</h2>
<p>u/YefimShifrin’s transcript (<a href="{C('kq97qqd')}">comment</a>) noted that “spaces are hard to make out at times and may have a
mistake or two”. His AZdecrypt output also had no diacritics, because the solver’s Romanian model is a 26-letter one. Re-reading every
glyph from the photo changes these spots:</p>
<table><thead><tr><th>Line</th><th>2024 transcript → decrypt</th><th>Here → reading</th><th>Why</th></tr></thead><tbody>{diff_rows}</tbody></table>
<p>The no-diacritics decrypt also shows where rare glyph classes were guessed. The j-glyph (2 uses) came out as <i>t</i>
(“avantat” for <i>avantaj</i>), and the â/î glyph came out as <i>a</i> (“asi” for <i>își</i>, “anviata” for <i>înviață</i>).
Every other class matches.</p>

<h2 id="solve">7. How it was solved</h2>
<ol>
<li>The poster said they got the photo from a friend of a friend who is a police officer, and that it was found next to the body.
u/NoConsideration482 suggested a substitution cipher.</li>
<li>u/YefimShifrin asked whether the text was expected to be in English
(<a href="{C('kq935qa')}">comment</a>). It “looked like a simple substitution but wasn’t cracking assuming it was English”, and the
poster’s history included a comment in another language (<a href="{C('kqcwdxp')}">explanation</a>). The poster answered that everyone involved was
Romanian (<a href="{C('kq93p6h')}">comment</a>).</li>
<li>u/YefimShifrin transcribed the glyphs as letters a–w and ran AZdecrypt with its Romanian language data, which returned readable
Romanian (<a href="{C('kq97qqd')}">comment</a>, top answer).</li>
<li>Translations followed: a now-deleted account (<a href="{C('kq9ixsk')}">comment</a>), a Romanian-speaking friend of the poster
(<a href="{C('kq9jwax')}">comment</a>), and a Google Translate pass by u/SquashNut707 (<a href="{C('kq9igkt')}">comment</a>).
In 2026 u/Chance-Accountant840 pointed out that the red header line is plain Romanian (<a href="{C('ottl4e3')}">comment</a>).</li>
<li>This page: every glyph was read and boxed by hand from zoomed crops (§3). Each class was checked by viewing all of its instances
side by side. The 2024 reading was confirmed, the five glyph errors in §6 were fixed, and the diacritics were restored from the glyph
classes and Romanian spelling.</li>
</ol>

<h2 id="notes">8. Notes on the text</h2>
<ul>
<li><b>Who is “Remus”?</b> Unknown. Commenters suggested the Remus of Romulus and Remus (u/Ok-Tangelo-7973), Remus Lupin from
Harry Potter (u/samehereagain), and the Prohibition-era bootlegger George Remus (u/AsleepLiteratureGeek). Remus is also a common
Romanian man’s name, so it may be someone the writer knew. A web search found no published source for “Fii pervers cu toată lumea,
dar nu te arăta”.</li>
<li><b>The writer.</b> The poster first called the writer a girl, then posted an update saying the writer was a man. Everything said in
the thread about the writer is second-hand and unverifiable, and it is not repeated here.</li>
<li><b>Tone.</b> As several commenters noticed, the note reads less like a farewell than a cynical life rule: everyone betrays,
so use people, give them something, and put yourself first. This fits the red header line about treachery.</li>
</ul>

<h2 id="tool">9. Encoder / decoder</h2>
<div class="card"><h3>Romanian → glyphs</h3>
<textarea id="encin" rows="2" lang="ro">folosește-te de oameni</textarea>
<div id="encout"></div>
<p class="small">Glyph classes: <code id="enccls"></code>. Letters with no glyph in the note (h k q w x y) are shown in red.
ș is written with the s glyph, and â and î share a glyph, as in the note.</p></div>
<div class="card"><h3>Glyph classes (a–w) → Romanian</h3>
<textarea id="decin" rows="2">ceh erge ijkcdjokba!!!</textarea>
<div class="out" id="decout"></div>
<p class="small">Class <code>r</code> decodes to s (or ș), and <code>s</code> decodes to î (or â). Pick the right one from Romanian spelling.</p></div>

<h2 id="files">10. Files and method</h2>
<ul>
<li><a href="decrypt.txt">decrypt.txt</a>: header lines, line-by-line Romanian with English gloss, normalised Romanian, English.</li>
<li><a href="transcription.txt">transcription.txt</a>: glyph-class transcription. <a href="transcription.json">transcription.json</a>:
every glyph and punctuation mark with its box (source-image pixels), class and plaintext letter.</li>
<li><a href="key.json">key.json</a>: key, shape descriptions, counts, reverse table.</li>
<li><code>work/manual_cuts.txt</code>: hand-read x-ranges; <code>work/build_boxes.py</code> checks them against
<code>work/classes.txt</code> and snaps shared edges to the lowest-ink column; <code>build_report.py</code> asserts that every glyph’s
class agrees with the Romanian reading before writing this page.</li>
<li>Helper views: <code>work/check_line.py</code> (boxes over one line), <code>work/contact.py</code> (all instances of each class),
<code>work/zoom_line.py</code>, <code>work/zoom_box.py</code>.</li>
</ul>

<h2 id="sources">11. Sources and credits</h2>
<ul>
<li>Post: <a href="{POST}">{E(POST)}</a> by u/reimatau5, 13 Feb 2024 (score about 4.8k).</li>
<li>Solution: u/YefimShifrin, transcript and AZdecrypt Romanian decrypt, <a href="{C('kq97qqd')}">{E(C('kq97qqd'))}</a>.</li>
<li>Translations: deleted account <a href="{C('kq9ixsk')}">kq9ixsk</a>, the poster’s friend <a href="{C('kq9jwax')}">kq9jwax</a>,
u/SquashNut707 <a href="{C('kq9igkt')}">kq9igkt</a>. Header line: u/Chance-Accountant840 <a href="{C('ottl4e3')}">ottl4e3</a>.</li>
<li>AZdecrypt by Jarl Van Eycke (homophonic and substitution solver with n-gram language models, including Romanian).</li>
<li>Romanian helpline information: <a href="https://findahelpline.com/organizations/telverde-antisuicid">findahelpline.com, TelVerde Antisuicid</a>.</li>
</ul>
</main>
<script>{JS}</script>
</body></html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(HTML)
print('index.html written;', NG, 'glyphs,', len(counts), 'classes')
