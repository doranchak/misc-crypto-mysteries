#!/usr/bin/env python3
"""Build index.html for the Syrupy-Soup "I fixed the text for my cipher" report.

Inputs (all inside this folder):
  work/words.json            word boxes (original-photo pixels), per text line
  work/annotations.json      plaintext for the quoted part + structural notes for the rest
  work/glyph_exemplars.json  exemplar boxes per letter (cropped to img/glyphs/)
  results/example_words.json example words (word, written order, note, crop) - no positions
  results/thread_saved.json  post + comments extracted from the saved thread page
Run:  python3 work/build_report.py
"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
J = lambda p: json.load(open(os.path.join(ROOT, p)))
words = J('work/words.json')['lines']
ann = J('work/annotations.json')
ex = J('work/glyph_exemplars.json')
examples = J('results/example_words.json')
PW, PH = 3024, 2900  # region of the photo shown in img/page.jpg

# ---------- visualizer boxes ----------
boxes = []
para_no = 0
line_names = {'t1': 'title line 1', 't2': 'title line 2', 't3': 'chapter heading',
              'p1': 'paragraph line 1', 'p2': 'paragraph line 2', 'p3': 'paragraph line 3',
              'p4': 'paragraph line 4', 'p5': 'paragraph line 5', 'p6': 'paragraph line 6',
              'p7': 'paragraph line 7'}
for ln, ws in words.items():
    for i, (kind, x0, y0, x1, y1) in enumerate(ws):
        key = f'{ln}.{i}'
        b = dict(k=key, line=line_names[ln], x=round(100*x0/PW, 2), y=round(100*y0/PH, 2),
                 w=round(100*(x1-x0)/PW, 2), h=round(100*(y1-y0)/PH, 2), kind=kind)
        if ln.startswith('p') and kind == 'w':
            para_no += 1
            b['n'] = para_no
        if key in ann['quoted']:
            plain, written, note = ann['quoted'][key]
            b.update(plain=plain, written=written, note=note, q=1)
        else:
            b.update(note=ann['notes'].get(key, ''), q=0)
        boxes.append(b)

# ---------- glyph exemplars ----------
def gfile(letter, k):
    name = {',': 'comma', '.': 'period', ':': 'colon'}.get(letter, letter)
    return f'img/glyphs/{name}_{k}.jpg'

def afile(letter, k):
    name = {',': 'comma', '.': 'period', ':': 'colon'}.get(letter, letter)
    return f'img/glyphs_alpha/{name}_{k}.png'

key_rows = []
for letter, items in ex.items():
    key_rows.append((letter, [(lab, gfile(letter, k), box) for k, (lab, box) in enumerate(items)]))

ENC = {'a': 0, 'b': 1, 'c': 0, 'd': 1, 'e': 1, 'f': 0, 'g': 0, 'h': 0, 'i': 0, 'k': 0, 'l': 0, 'm': 0,
       'n': 0, 'o': 0, 'p': 0, 'r': 0, 's': 0, 't': 0, 'u': 0, 'v': 0, 'w': 0, 'y': 0, 'z': 0,
       ',': 0, '.': 0, ':': 0}
enc_glyphs = {}
for L, k in ENC.items():
    lab, box = ex[L][k]
    enc_glyphs[L] = dict(src=afile(L, k), h=box[3]-box[1], w=box[2]-box[0])

thread = J('results/thread_saved.json')

def esc(s):
    return html.escape(s, quote=True)

# ---------- page ----------
css = r"""
:root{--bg:#fafaf8;--fg:#1d1d1b;--muted:#666662;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;
--warn:#a4400f;--warn-bg:#fbeadf;--hl:#e0452b;--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1100px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:1.6rem;margin:0 0 4px;line-height:1.25}
h2{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}
h3{font-size:1rem;margin:22px 0 6px}
p{margin:8px 0}.sub{color:var(--muted);margin-bottom:18px}
code,.mono{font-family:var(--mono);font-size:.9em}
a{color:var(--accent)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
.status{background:var(--accent-bg);border-color:var(--accent)}
.status .big{font-size:1.12rem;font-weight:650;line-height:1.45}
.warnc{background:var(--warn-bg);border-color:var(--warn)}
.label{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.pt{font-family:var(--mono);font-size:1.02rem;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin:8px 0;word-break:break-word}
table{border-collapse:collapse;font-size:.9rem}
th,td{border-bottom:1px solid var(--line);padding:4px 10px;text-align:left;vertical-align:middle}
th{color:var(--muted);font-weight:600}
ul,ol{margin:6px 0 6px 22px;padding:0}li{margin:4px 0}
.small{font-size:.88rem;color:var(--muted)}
details{margin:8px 0}summary{cursor:pointer;color:var(--muted);font-size:.92rem}
.btn{font:inherit;font-size:.88rem;padding:4px 12px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;cursor:pointer}
.btn:hover{border-color:var(--accent)}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0}
textarea{width:100%;min-height:70px;resize:vertical;font-family:var(--mono);font-size:.9rem;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:6px 8px}
nav.toc{font-size:.92rem;columns:2;column-gap:30px}nav.toc a{display:block;margin:2px 0}
@media (max-width:700px){nav.toc{columns:1}}
figure{margin:10px 0}figcaption{font-size:.85rem;color:var(--muted);margin-top:4px}
figure img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:8px;display:block}
.scroll{overflow-x:auto}
blockquote{margin:8px 0;padding:6px 12px;border-left:3px solid var(--line);color:#333;background:#fff}
/* visualizer */
#viz{position:relative;width:100%;max-width:1000px;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}
#viz img{width:100%;display:block}
#viz .bx{position:absolute;border:2px solid rgba(11,110,79,.55);border-radius:4px;cursor:pointer;background:rgba(11,110,79,.06)}
#viz .bx.np{border-color:rgba(106,76,226,.45);background:rgba(106,76,226,.05)}
#viz .bx.pu{border-color:rgba(164,64,15,.5);background:rgba(164,64,15,.05)}
#viz .bx:hover,#viz .bx.on{border-color:var(--hl);background:rgba(224,69,43,.13)}
#viz.nob .bx{border-color:transparent;background:transparent}
#viz.nob .bx.on{border-color:var(--hl)}
#vinfo{min-height:4.5em}
.wtag{display:inline-block;font-family:var(--mono);background:#f1efe8;border-radius:4px;padding:0 5px;margin:0 2px}
.inter{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;margin:10px 0}
.inter .w{text-align:center}
.inter .w img{height:72px;border:1px solid var(--line);border-radius:6px;background:#fff}
.inter .w .t1{font-family:var(--mono);font-size:.9rem;color:var(--hl)}
.inter .w .t2{font-family:var(--mono);font-size:.95rem;font-weight:650}
.exgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px}
.exgrid .e{border:1px solid var(--line);border-radius:8px;background:#fff;padding:6px 8px;text-align:center}
.exgrid .e img{max-height:80px;max-width:100%}
.exgrid .e .t1{font-family:var(--mono);color:var(--hl)}
.exgrid .e .t2{font-family:var(--mono);font-weight:650}
.exgrid .e .t3{font-size:.78rem;color:var(--muted)}
.keytab td img{height:64px;border:1px solid var(--line);border-radius:5px;background:#fff;margin:2px}
.keytab td.L{font-family:var(--mono);font-size:1.3rem;font-weight:700;text-align:center;width:3em}
/* encoder */
#encout{background:#fff;border:1px solid var(--line);border-radius:8px;padding:14px;min-height:90px;line-height:1}
#encout .ew{display:inline-flex;align-items:center;margin:6px 16px 18px 0;vertical-align:middle}
#encout .g{position:relative;display:inline-block;margin:0 -2px}
#encout .g img{mix-blend-mode:multiply;display:block}
#encout .g .subg{position:absolute;left:10%;top:88%;mix-blend-mode:multiply}
#encout .miss{display:inline-block;border:1px dashed #aaa;border-radius:4px;font-family:var(--mono);padding:4px 6px;margin:0 2px;color:#888}
.ok{color:var(--accent)}.bad{color:var(--warn)}
"""

def interlinear(keys):
    out = ['<div class="inter">']
    for k in keys:
        plain, written, note = ann['quoted'][k]
        img = f'img/words/{k.replace(".", "_")}.jpg'
        out.append(f'<div class="w" title="{esc(note)}"><img src="{img}" alt="cipher word {esc(plain)}"><div class="t1">{esc(written)}</div><div class="t2">{esc(plain)}</div></div>')
    out.append('</div>')
    return '\n'.join(out)

t1 = ['t1.0', 't1.1', 't1.2', 't1.3']; t2 = ['t2.0', 't2.1', 't2.2']; t3 = ['t3.0', 't3.1', 't3.2']
p1 = [f'p1.{i}' for i in range(8)]; p2 = ['p2.0', 'p2.1', 'p2.2']

ex_html = ['<div class="exgrid">']
for plain, written, note, img in examples:
    ex_html.append(f'<div class="e"><img src="{img}" alt="cipher word {esc(plain)}"><div class="t1">{esc(written)}</div><div class="t2">{esc(plain)}</div><div class="t3">{esc(note)}</div></div>')
ex_html.append('</div>')
ex_html = '\n'.join(ex_html)

LETTER_DESC = {
 'a': 'a wave (∼); long and sweeping when it starts a word', 'b': 'a small closed loop (B in Bilbo, Baggins, Back; b in bare)',
 'c': 'small loop with a tick (comfort); in Back a loop running into a tall flagged stroke (tentative)',
 'd': 'tall slash ( / ), sometimes /\\ or a plain tall bar', 'e': 'loop with a flat top bar; variant: a small cross + with a loop',
 'f': 'double wave ≈', 'g': 'crossed loop ∝ (like ∞)', 'h': 'C / c shape at the edge of a word; a ʒ-like hook with a top stroke inside a word',
 'i': 'reversed c ( ↄ ), sometimes with a tall ascender', 'k': 'C with a loop on top and a long stem (Back only, tentative)',
 'l': 'small loop with a top tick (σ)', 'm': 'small e-like loop ( ɘ )', 'n': 'C with a curl on top (ᘓ); plain C / ɛ at word end',
 'o': 'hook-loop, closed loop with a tail, or U shape', 'p': 'double peak ʌʌ (capital P in Party; small p only inside Unexpected)',
 'r': '2-shape with a loop at the bottom and a long tail', 's': 'U with a tall arm, or a short tall bar', 't': '7-shape: flat top and a long down stroke; capital T = long wave + stroke',
 'u': 'raised 3-shape ( ɜ )', 'v': 'hump with a flag (lived)', 'w': 'loop followed by a wave', 'y': 'loop or open U loop', 'z': '3-shape (oozy only, tentative)',
 ',': 'comma: a long-s-like sign ( ʆ ) written in FRONT of the word it follows', '.': 'full stop: a long slash after the word', ':': 'colon: a tall bar',
}
key_html = ['<table class="keytab"><tr><th>letter</th><th>glyph(s) cut from the photo</th><th>description</th></tr>']
for letter, items in key_rows:
    imgs = ''.join(f'<img src="{src}" alt="{esc(letter)} glyph" title="{esc(lab)}">' for lab, src, box in items)
    labs = '; '.join(esc(lab) for lab, src, box in items)
    key_html.append(f'<tr><td class="L">{esc(letter)}</td><td>{imgs}<div class="small">{labs}</div></td><td>{esc(LETTER_DESC.get(letter, ""))}</td></tr>')
key_html.append('<tr><td class="L">j q x</td><td class="small">not present (x and p occur only inside the ligature of <i>Unexpected</i>)</td><td></td></tr>')
key_html.append('</table>')
key_html = '\n'.join(key_html)

GLYPH2L = [
 ('wave ∼', 'a (also the lead-in of w)'), ('double wave ≈', 'f'), ('crossed loop ∝', 'g'),
 ('7-shape (flat top, long stroke)', 't (T); a very long one = full stop'), ('tall slash / or /\\', 'd'), ('tall bar |', 'colon; short ones = s or d inside words'),
 ('reversed c ↄ', 'i'), ('C with a curl on top ᘓ', 'n (word-initial); h in There'), ('plain C / ɛ', 'n (word-final), h (the, there)'),
 ('ʒ-hook with a top stroke', 'h (hole, hobbit, with)'), ('raised 3 ɜ', 'u (also z in oozy)'), ('2-shape with bottom loop', 'r'),
 ('loop with flat top bar', 'e (also l with a shorter tick)'), ('cross + with loop', 'e'), ('small closed loop', 'b, o, y, l, c (told apart mostly by the joins)'),
 ('small e-like loop ɘ', 'm'), ('U with a tall arm', 's'), ('U shape', 'o, y'), ('hump with flag', 'v'), ('double peak ʌʌ', 'P'),
 ('long-s sign ʆ before a word', 'comma after that word'), ('a glyph written below the line', 'the same letter doubled (bb, ee, gg, ll, tt, oo, Aa)'),
]
g2l_html = ['<table><tr><th>glyph shape</th><th>letter(s)</th></tr>']
for g, l in GLYPH2L:
    g2l_html.append(f'<tr><td>{esc(g)}</td><td class="mono">{esc(l)}</td></tr>')
g2l_html.append('</table>')
g2l_html = '\n'.join(g2l_html)

comments_html = []
import re
for c in sorted(thread['comments'], key=lambda c: c['created']):
    if c['author'] == 'AutoModerator':
        continue
    txt = re.sub(r'\s+', ' ', c['text']).strip()
    ind = ' style="margin-left:%dpx"' % (24*int(c['depth'])) if int(c['depth']) else ''
    comments_html.append(f'<li{ind}><b>u/{esc(c["author"])}</b> <span class="small">({esc(c["created"][:10])})</span>: {esc(txt)}</li>')
comments_html = '\n'.join(comments_html)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>I fixed the text for my cipher (r/codes 1k5r9du): solved, the opening of The Hobbit in a home-made cursive script with end-pair letter swaps</title>
<style>{css}</style>
</head>
<body>
<main>
<h1>“I fixed the text for my cipher !!!” (r/codes, u/Syrupy-Soup)</h1>
<p class="sub">A page of flowing home-made cursive glyphs, posted 23 April 2025. Solved here, 26 December 2026.</p>

<div class="card status">
<div class="label">Result: solved</div>
<div class="big">The page is the title page and opening of <i>The Hobbit</i> by J.R.R. Tolkien, framed as Bilbo’s own book: “There and Back Again / by Bilbo Baggins / An Unexpected Party”, followed by the first paragraph of Chapter I, which begins “In a hole in the ground there lived a hobbit.”</div>
<p>The script is a simple substitution (one glyph per letter, written joined-up), with three extra rules:</p>
<ol>
<li><b>End-pair swap.</b> In every word the first two letters swap places and so do the last two (<i>hobbit</i> → <span class="wtag">ohbbti</span>, <i>ground</i> → <span class="wtag">rgoudn</span>). Three-letter words swap only the last two (<i>the</i> → <span class="wtag">teh</span>), and two-letter words simply swap (<i>In</i> → <span class="wtag">nI</span>).</li>
<li><b>Doubled letters are written once, below the line</b>, like a subscript: the <i>bb</i> of hobbit, the <i>ee</i> of There, the <i>gg</i> of Baggins, the <i>ll</i> of filled.</li>
<li><b>Punctuation:</b> a comma is a long-s-like sign put <i>in front</i> of the word it follows; a full stop is a long slash; a colon is a tall bar.</li>
</ol>
<p class="small">Nobody in the thread solved it. The text is still under copyright, so this page quotes only the headings and the first sentence; every other word is checked against the book but only shown as isolated examples (section 5). The encoder in section 8 will draw any text you type.</p>
</div>

<nav class="toc card">
<div class="label">Contents</div>
<a href="#source">1. The post, the thread and the earlier version</a>
<a href="#image">2. The page, with an interactive overlay</a>
<a href="#transcription">3. Transcription and reading</a>
<a href="#rules">4. The rules of the script</a>
<a href="#examples">5. Every kind of word, with its glyphs</a>
<a href="#key">6. Key: letter → glyph</a>
<a href="#key2">7. Key: glyph → letter</a>
<a href="#tools">8. Encoder and decoder</a>
<a href="#how">9. How it was solved</a>
<a href="#open">10. Uncertain readings and notes</a>
<a href="#credits">11. Sources and credits</a>
<a href="#files">12. Files</a>
</nav>

<h2 id="source">1. The post, the thread and the earlier version</h2>
<p>Posted to r/codes by <b>u/Syrupy-Soup</b> on 23 April 2025 at 05:10 UTC: <a href="https://www.reddit.com/r/codes/comments/1k5r9du/i_fixed_the_text_for_my_cipher/">reddit.com/r/codes/comments/1k5r9du</a> (image: <a href="https://i.redd.it/6gag3vwrpiwe1.jpeg">i.redd.it/6gag3vwrpiwe1.jpeg</a>). The same image went to r/Cipher a minute later as “I fixed my cipher !!!” (<a href="https://www.reddit.com/r/Cipher/comments/1k5ra7t/i_fixed_my_cipher/">1k5ra7t</a>). The post text:</p>
<blockquote>{esc(thread['post_body'])}</blockquote>
<h3>The earlier version</h3>
<p>About two hours earlier the same user had posted a first version, “Cipher I made !!”, to r/codes (<a href="https://www.reddit.com/r/codes/comments/1k5oxbs/cipher_i_made/">1k5oxbs</a>) and r/Cipher (<a href="https://www.reddit.com/r/Cipher/comments/1k5ow5m/cipher_i_made/">1k5ow5m</a>). Its text said there were “a few rules”, that the text was “not just a random paragraph”, and that there might be “some grammar errors in there (2 or three I think)”. <b>u/GIRASOL-GRU</b> replied that putting out a challenge cipher with known, fixable errors is a turn-off for solvers; the OP answered “Yeah that’s a good point, I’ll take this down and fix them”, and posted this corrected page. The first image is gone (i.redd.it returns 404 for <span class="mono">rkrcbqip1iwe1.jpeg</span> and <span class="mono">22epcb5e1iwe1.jpeg</span>; the Wayback Machine was offline when checked), so the two versions can’t be compared. Neither thread was solved. The user’s post history was read from the PullPush archive (Arctic Shift was down that day).</p>
<h3>Comments on the fixed version (r/codes)</h3>
<ul>
{comments_html}
</ul>
<p>On the r/Cipher copy, <b>u/Thrills4Shills</b> wrote “It's mirror written” and <b>u/Glittering-Diver-651</b> wrote “congrats”. The OP’s replies hold the two hints that matter: it is a cursive script, and it is “basically” letter-for-symbol “but then it’s also jumbled in a specific way”. <b>u/No_Pen_3825</b> was right that the last sign is punctuation: it is the full stop.</p>

<h2 id="image">2. The page, with an interactive overlay</h2>
<p>Click a box. Green boxes are the quoted part (headings and first sentence), purple boxes are the rest of the paragraph (shown with structure only), brown boxes are punctuation. <button class="btn" id="togb">hide boxes</button></p>
<div id="viz"><img src="img/page.jpg" alt="the cipher page: three heading lines and a seven-line paragraph in flowing pen glyphs"></div>
<div class="card" id="vinfo">Click a word.</div>
<p class="small">Full-size photo: <a href="src/6gag3vwrpiwe1.jpg">src/6gag3vwrpiwe1.jpg</a> (3024 × 4032).</p>

<h2 id="transcription">3. Transcription and reading</h2>
<p>Each word below shows the crop, the letters in the order they are written (red), and the plain word (black).</p>
<h3>Title line 1</h3>
{interlinear(t1)}
<h3>Title line 2</h3>
{interlinear(t2)}
<h3>Chapter heading</h3>
{interlinear(t3)}
<h3>Paragraph, first sentence</h3>
{interlinear(p1)}
{interlinear(p2)}
<h3>The rest of the paragraph</h3>
<p>The remaining six lines hold the rest of the first paragraph of Chapter I, word for word: 43 more words, from “Not a nasty, dirty, wet hole …” to “… and that means comfort.” Line by line, the words have these letter counts (✱ = comma sign in front, ↓ = doubled letter written below):</p>
<div class="pt">line 2: 1 6↓ . | 3 1 5✱ 5✱ 3 4✱<br>line 3: 6↓ 4 3 4 2 5 3 2<br>line 4: 4↓ 5✱↓ 3 3 1 3✱ 4 5<br>line 5: 4 4 7 2 2 2 3 4 2 2<br>line 6: 2 3 : 2 3 1 6↓ 4✱ 3 4↓<br>line 7: 5 7 .</div>
<p>All 53 words of the paragraph and all 10 heading words fit the same rules (see section 5 for each distinct word). The only difference from the printed book is a missing comma after <i>bare</i> in “a dry, bare, sandy hole”; the hyphen of <i>hobbit-hole</i> is not written; and there are two small dots that are probably stray (after the second <i>a</i> on line 2, and after <i>Again</i>).</p>

<h2 id="rules">4. The rules of the script</h2>
<h3>4.1 End-pair swap</h3>
<p>Take the word, swap letters 1 and 2, then swap the last two letters. Middle letters stay where they are. Applying the same swap again restores the word, so encoding and decoding are the same operation.</p>
<table>
<tr><th>length</th><th>rule</th><th>examples</th></tr>
<tr><td>1</td><td>unchanged</td><td><i>a</i> → <span class="wtag">a</span></td></tr>
<tr><td>2</td><td>swap</td><td><i>In</i> → <span class="wtag">nI</span>, <i>An</i> → <span class="wtag">nA</span>, <i>by</i> → <span class="wtag">yb</span></td></tr>
<tr><td>3</td><td>only the last two swap</td><td><i>the</i> → <span class="wtag">teh</span>, <i>and</i> → <span class="wtag">adn</span></td></tr>
<tr><td>4</td><td>1↔2, 3↔4</td><td><i>hole</i> → <span class="wtag">ohel</span>, <i>Back</i> → <span class="wtag">aBkc</span></td></tr>
<tr><td>5</td><td>1↔2, 4↔5</td><td><i>There</i> → <span class="wtag">hTeer</span>, <i>Party</i> → <span class="wtag">aPryt</span>, <i>Bilbo</i> → <span class="wtag">iBlob</span></td></tr>
<tr><td>6</td><td>1↔2, 5↔6</td><td><i>hobbit</i> → <span class="wtag">ohbbti</span>, <i>ground</i> → <span class="wtag">rgoudn</span></td></tr>
<tr><td>7</td><td>1↔2, 6↔7</td><td><i>Baggins</i> → <span class="wtag">aBggisn</span></td></tr>
<tr><td>10</td><td>1↔2, 9↔10</td><td><i>Unexpected</i> → <span class="wtag">nUexpectde</span></td></tr>
</table>
<p>This is presumably what the OP meant by “jumbled in a specific way”. It is also why the obvious crib failed at first: <i>In</i> and <i>An</i> start with the same glyph (the n), and the lone <i>a</i> is the same wave that ends <i>An</i>.</p>
<h3>4.2 Doubled letters</h3>
<p>When the swapped word has the same letter twice in a row, it is written once, below the line, under the letter before it. This happens with <i>hobbit</i> (bb), <i>There/there</i> (ee, a small cross), <i>Baggins</i> (gg), <i>filled</i> and <i>smell</i> (ll), <i>that</i> (tt, a long 7 below), and <i>Again</i>, where the swap puts A next to a (<span class="wtag">gAani</span>), so one wave hangs under the g. In <i>oozy</i> the two o’s are drawn as two stacked loops.</p>
<h3>4.3 Punctuation and capitals</h3>
<p>Commas become a long-s-like sign (ʆ) placed <i>in front of</i> the word they follow, which fits the mirrored feel of the script (u/Thrills4Shills’ “mirror written”). The full stops after <i>hobbit</i> and <i>comfort</i> are long slashes that reach into the next line; the colon after <i>eat</i> is a tall bar. Capitals are the same letters drawn bigger (the T of <i>There</i>, the B of <i>Bilbo</i> and <i>Baggins</i>, the P of <i>Party</i>); <i>In</i> and <i>in</i> are identical.</p>

<h2 id="examples">5. Every kind of word, with its glyphs</h2>
<p>Every distinct word of the page that is not in the quoted part, sorted by length (not in text order). Red is the written order, black the word.</p>
{ex_html}

<h2 id="key">6. Key: letter → glyph</h2>
<p>All letters that occur, with glyphs cut from the photo. Because the writing is joined-up, a glyph changes a little with its neighbours; the main variants are shown. Hover a glyph to see where it was cut from.</p>
{key_html}

<h2 id="key2">7. Key: glyph → letter</h2>
{g2l_html}
<p class="small">Several letters are built on a small loop (b, o, y, l, c, e). In context they are easy to tell apart because the word is known, but from the glyphs alone some are ambiguous; see section 10.</p>

<h2 id="tools">8. Encoder and decoder</h2>
<h3>Encoder: text → script</h3>
<p>Type any English text. It is swapped, doubled letters are put below the line, punctuation is moved, and each letter is drawn with a glyph cut from the photo (j, q and x have no glyph and are shown in a dashed box).</p>
<textarea id="encin">There and Back Again
by Bilbo Baggins
In a hole in the ground there lived a hobbit.</textarea>
<div class="row"><button class="btn" id="encbtn">draw</button><span class="small">written order: <span id="encord" class="mono"></span></span></div>
<div id="encout"></div>
<h3>Decoder: written order → text</h3>
<p>Type letters in the order they appear on the page (one word per space-separated group, doubled letters spelled out). The end-pair swap is its own inverse, so this undoes it.</p>
<textarea id="decin">hTeer adn aBkc gAani yb iBlob aBggisn nA nUexpectde aPryt</textarea>
<div class="row"><button class="btn" id="decbtn">decode</button></div>
<div class="pt" id="decout"></div>

<h2 id="how">9. How it was solved</h2>
<ol>
<li><b>Layout.</b> A short centred line, a second line of three words, a heading and a paragraph look like a title page and the start of a chapter. The post says the text “is from something”.</li>
<li><b>Word pattern.</b> In the first paragraph line, words 1 and 4 are identical, word 2 is a single wave, and the same single wave stands alone four more times. In the second line it appears as words 1 and 4, with a long slash (a full stop) after word 2. “In a hole in the ground there lived a hobbit. Not a nasty …” fits this exactly: <i>In … in</i>, <i>a</i>, and “<i>a</i> hobbit. Not <i>a</i>”. The paragraph has 53 words, the same as the book’s first paragraph if <i>hobbit-hole</i> is counted as two.</li>
<li><b>The swap.</b> <i>In</i> and <i>An</i> both start with the same C-shaped glyph and end with i and the a-wave, so the n comes first. <i>it</i> = 7 + ↄ and <i>to</i> = loop + 7 give t = 7 with the letters reversed, yet <i>hobbit</i> ends in the same 7 + ↄ, so it is not a plain reversal. Checking three-, four-, five- and six-letter words (<i>and, eat, was, Not, wet</i>; <i>hole, with, ends</i>; <i>nasty, sandy, lived, Party</i>; <i>hobbit, ground</i>) gave one consistent rule: swap the first pair and the last pair.</li>
<li><b>Doubled letters.</b> The odd glyphs hanging below the line sit exactly in words with double letters (hobbit, filled, oozy, smell, that, There, there).</li>
<li><b>Commas.</b> The long-s sign starts exactly the words that a comma follows in the book (<i>nasty, dirty, hole, smell, dry, hole</i>).</li>
<li><b>Title page.</b> Line 1 is “There and Back Again” (its <i>and</i> matches the <i>and</i> of the paragraph). Line 2 looked like “by J.R.R. Tolkien” but the glyphs did not fit; its last word holds a subscript g-glyph, which suggested a double g, and <span class="wtag">a?ggi?n</span> unswapped is <i>Baggins</i>. So line 2 is “by Bilbo Baggins”: the title of Bilbo’s own memoir in the story, which the OP put on the title page. The heading is the Chapter I title, “An Unexpected Party”.</li>
</ol>
<p>The rule was found by hand from crops of every word (the scripts in <span class="mono">work/</span> only cut and lay out the crops); no statistical solver was needed once the opening sentence was recognised.</p>

<h2 id="open">10. Uncertain readings and notes</h2>
<ul>
<li>The middle of <i>Unexpected</i> (x, p, e, c) is one tight ligature; only the outer letters can be cut apart with confidence.</li>
<li>The k and c of <i>Back</i>, the z and y of <i>oozy</i>, and the n of <i>Again</i> (a tall U form) are the weakest letter readings; the words themselves are certain.</li>
<li>h has two looks: a C at the edge of a word (There, there, the, that) and a ʒ-like hook inside a word (hole, hobbit, with). Whether the OP sees these as one letter in two joins is a guess.</li>
<li>u/Thrills4Shills’ “mirror written” is partly true: punctuation is mirrored to the front, and the swaps work symmetrically at the two ends of a word, but the words still run left to right.</li>
<li>Some commenters compared the look to Balinese script. The cross under a letter and the slash punctuation also resemble Baybayin, but the letters are the OP’s own invention; no existing script fits.</li>
</ul>

<h2 id="credits">11. Sources and credits</h2>
<ul>
<li>Puzzle, script and handwriting: <b>u/Syrupy-Soup</b>. Posts: <a href="https://www.reddit.com/r/codes/comments/1k5r9du/i_fixed_the_text_for_my_cipher/">r/codes 1k5r9du</a>, <a href="https://www.reddit.com/r/Cipher/comments/1k5ra7t/i_fixed_my_cipher/">r/Cipher 1k5ra7t</a>; earlier version <a href="https://www.reddit.com/r/codes/comments/1k5oxbs/cipher_i_made/">r/codes 1k5oxbs</a>, <a href="https://www.reddit.com/r/Cipher/comments/1k5ow5m/cipher_i_made/">r/Cipher 1k5ow5m</a>.</li>
<li>Thread comments: u/GIRASOL-GRU (Balinese comparison; advice on the first version), u/No_Pen_3825 (spotted the final sign as punctuation), u/Careless-Pirate-8147 (asked the question that drew out the “jumbled” hint), u/Thrills4Shills (“mirror written”), u/Glittering-Diver-651.</li>
<li>Plaintext source: J.R.R. Tolkien, <i>The Hobbit, or There and Back Again</i> (1937), Chapter I “An Unexpected Party”. Quoted here only in part.</li>
<li>Archives: PullPush API (<a href="https://api.pullpush.io/">api.pullpush.io</a>) for the user’s posts and comments; the thread page saved by the collection owner.</li>
<li>Decipherment and report: this page (26 December 2026).</li>
</ul>

<h2 id="files">12. Files</h2>
<ul>
<li><a href="src/6gag3vwrpiwe1.jpg">src/6gag3vwrpiwe1.jpg</a>: the original photo. <a href="src/thread_saved_page.html">src/thread_saved_page.html</a>: saved thread page.</li>
<li><a href="results/thread_saved.json">results/thread_saved.json</a>: post and comments extracted from the saved page; <span class="mono">results/pp_*.json</span>: PullPush records of the user’s posts and comments and of the four threads.</li>
<li><a href="results/example_words.json">results/example_words.json</a>: the example words of section 5.</li>
<li><span class="mono">work/words.json</span> (word boxes), <span class="mono">work/glyph_exemplars.json</span> (glyph boxes), <span class="mono">work/annotations.json</span> (readings of the quoted part); scripts <span class="mono">extract_thread.py</span>, <span class="mono">ruler_crops.py</span>, <span class="mono">ruler_zoom.py</span>, <span class="mono">sheet.py</span>, <span class="mono">crop_glyphs.py</span>, <span class="mono">crop_examples.py</span>, <span class="mono">word_sheet.py</span>, <span class="mono">render_script_chart.py</span> (Baybayin comparison chart), <span class="mono">build_report.py</span> (this page). The map from word positions to the copyrighted words is deliberately not stored here.</li>
<li><span class="mono">img/glyphs/</span>, <span class="mono">img/words/</span>: crops; <span class="mono">img/glyphs_alpha/</span>: transparent glyphs for the encoder (<span class="mono">work/make_alpha_glyphs.py</span>); <span class="mono">img/page.jpg</span>: visualizer image; <span class="mono">img/ref_baybayin_*.png</span>: Baybayin reference charts.</li>
</ul>
</main>
<script>
const BOXES = {json.dumps(boxes)};
const ENCG = {json.dumps(enc_glyphs)};
const viz = document.getElementById('viz'), info = document.getElementById('vinfo');
function esc(s){{return String(s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));}}
BOXES.forEach(b=>{{
  const d=document.createElement('div');
  d.className='bx'+(b.kind==='p'?' pu':(b.q?'':' np'));
  Object.assign(d.style,{{left:b.x+'%',top:b.y+'%',width:b.w+'%',height:b.h+'%'}});
  d.title=b.q?b.plain:(b.kind==='p'?'punctuation':'paragraph word '+b.n);
  d.onclick=()=>{{
    viz.querySelectorAll('.bx.on').forEach(e=>e.classList.remove('on')); d.classList.add('on');
    let h='<div class="label">'+esc(b.line)+(b.n?' · paragraph word '+b.n+' of 53':'')+'</div>';
    if(b.q) h+='<div>written order <span class="wtag">'+esc(b.written)+'</span> → <b>'+esc(b.plain)+'</b></div>'+(b.note?'<div class="small">'+esc(b.note)+'</div>':'');
    else h+='<div>'+esc(b.note)+'</div><div class="small">Not spelled out here (copyrighted text); see section 5 for this word among the examples, or type the paragraph into the encoder.</div>';
    info.innerHTML=h;
  }};
  viz.appendChild(d);
}});
document.getElementById('togb').onclick=function(){{viz.classList.toggle('nob');this.textContent=viz.classList.contains('nob')?'show boxes':'hide boxes';}};
function swapWord(w){{
  const a=w.split(''); const n=a.length;
  if(n===2){{[a[0],a[1]]=[a[1],a[0]];}}
  else if(n===3){{[a[1],a[2]]=[a[2],a[1]];}}
  else if(n>=4){{[a[0],a[1]]=[a[1],a[0]];[a[n-2],a[n-1]]=[a[n-1],a[n-2]];}}
  return a.join('');
}}
function tokens(text){{
  // words with trailing punctuation; hyphens split words
  const out=[]; text.replace(/-/g,' ').split(/\\s+/).filter(Boolean).forEach(t=>{{
    const m=t.match(/^([^A-Za-z]*)([A-Za-z']*)([^A-Za-z]*)$/); if(!m) return;
    out.push({{word:m[2].replace(/'/g,''),post:m[3]}});
  }}); return out;
}}
const SCALE=0.42;
function gimg(ch,sub){{
  const g=ENCG[ch]; if(!g) return null;
  const im=document.createElement('img'); im.src=g.src; im.alt=ch;
  im.style.height=Math.round(g.h*SCALE*(sub?0.6:1))+'px';
  if(sub) im.className='subg';
  return im;
}}
function encode(){{
  const out=document.getElementById('encout'); out.innerHTML=''; const ord=[];
  document.getElementById('encin').value.split(/\\n/).forEach(line=>{{
    const row=document.createElement('div');
    tokens(line).forEach(t=>{{
      const sw=swapWord(t.word); ord.push(sw+(t.post.includes(',')?',':''));
      const ew=document.createElement('span'); ew.className='ew';
      if(t.post.includes(',')){{const c=gimg(',');if(c){{const s=document.createElement('span');s.className='g';s.appendChild(c);ew.appendChild(s);}}}}
      const L=sw.toLowerCase();
      for(let i=0;i<L.length;i++){{
        const ch=L[i]; const s=document.createElement('span'); s.className='g';
        const im=gimg(ch);
        if(im){{s.appendChild(im);}} else {{s.className='miss';s.textContent=ch;}}
        if(i+1<L.length && L[i+1]===ch && im){{const sub=gimg(ch,true); if(sub) s.appendChild(sub); i++;}}
        ew.appendChild(s);
      }}
      ['.',':'].forEach(p=>{{if(t.post.includes(p)){{const c=gimg(p);if(c){{const s=document.createElement('span');s.className='g';s.appendChild(c);ew.appendChild(s);}}}}}});
      row.appendChild(ew);
    }});
    out.appendChild(row);
  }});
  document.getElementById('encord').textContent=ord.join(' ');
}}
function decode(){{
  const t=document.getElementById('decin').value;
  document.getElementById('decout').textContent=t.split(/(\\s+)/).map(x=>/\\s/.test(x)?x:x.replace(/[A-Za-z]+/g,swapWord)).join('');
}}
document.getElementById('encbtn').onclick=encode; document.getElementById('decbtn').onclick=decode;
encode(); decode();
</script>
</body>
</html>
"""
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html', len(page), 'bytes;', len(boxes), 'boxes')
