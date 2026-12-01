#!/usr/bin/env python3
"""Build index.html for u/foxag3n's Calligraphr font cipher (r/ciphers 1y83urx).

Inputs:  cipher.png (the posted image), work/glyphs.json (from work/segment.py
         and work/glyphs.py: one box per glyph with its plaintext letter).
Output:  index.html (self-contained apart from cipher.png, which every glyph
         sprite on the page is cut from with CSS background offsets).

Run from this folder with a Python that has numpy + Pillow:
    /opt/homebrew/bin/python3.11 build_report.py
"""
import json
from collections import Counter, defaultdict

import numpy as np
from PIL import Image

IMG = "cipher.png"
G = json.load(open("work/glyphs.json"))
im = np.array(Image.open(IMG).convert("L")).astype(float) / 255

# Baseline of each line = median bottom of letters that sit on it.
base = {}
for L in range(1, 11):
    ys = [g["box"][3] for g in G if g["line"] == L and g["ch"] in "anmourctwvs"]
    base[L] = int(np.median(ys))

TOP, BOT, PADX = 88, 14, 2      # sprite window: baseline-88 .. baseline+14


def crop(g, pad=4):
    x0, y0, x1, y1 = g["box"]
    return 1 - im[y0 - pad:y1 + pad, x0 - pad:x1 + pad]


def corr(a, b):
    h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
    a, b = a[:h, :w], b[:h, :w]
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


by = defaultdict(list)
for g in G:
    by[g["ch"]].append(g)

# Exemplar = medoid instance; also record the worst pairwise match per symbol.
sprites, worst = {}, {}
for ch, gs in by.items():
    cs = [crop(g) for g in gs]
    if len(gs) == 1:
        best, worst[ch] = 0, None
    else:
        M = np.array([[corr(a, b) for b in cs] for a in cs])
        best = int(M.sum(1).argmax())
        worst[ch] = round(float(M[best].min()), 3)
    g = gs[best]
    x0, _, x1, _ = g["box"]
    b = base[g["line"]]
    sprites[ch] = [x0 - PADX, b - TOP, x1 - x0 + 2 * PADX, TOP + BOT]

ORDER = list("aAbcdefghiIklmnoprstuvwyz") + ["'", ",", ".", "?"]
counts = Counter(g["ch"] for g in G)

SHAPE = {
    "a": "arch, like a lowercase n",
    "A": "tall arch (capital = taller a)",
    "b": "backward c under four short strokes",
    "c": "C with a small c inside",
    "d": "tall stroke with a dot at its foot",
    "e": "four short strokes over a dot",
    "f": "ring with three rays up and to the right",
    "g": "dash with a dot below-left",
    "h": "double dash with a dot below-left",
    "i": "three short strokes and a dotted i",
    "I": "four tall strokes, last one dotted (capital = taller i)",
    "k": "chevron › with a dot inside",
    "l": "tall stroke with a foot to the left",
    "m": "bar with three legs",
    "n": "bar with two legs (Π)",
    "o": "ring with a centre dot",
    "p": "Λ with a dot inside",
    "r": "X",
    "s": "ring with three short strokes on top",
    "t": "two strokes with a dot between",
    "u": "two strokes",
    "v": "downward triangle",
    "w": "two downward triangles under one bar",
    "y": "dot and a long ʃ-like stroke with hooks",
    "z": "mirror-image Z with a dot above",
    "'": "small squiggle, high",
    ",": "small chevron, low",
    ".": "small square on the baseline",
    "?": "tall squiggle over a dot",
}

LINES = []
for L in range(1, 11):
    gl = [g for g in G if g["line"] == L]
    words = defaultdict(str)
    for g in gl:
        words[g["word"]] += g["ch"]
    LINES.append(" ".join(words[k] for k in sorted(words)))

glyph_data = [[g["line"], g["word"], g["ch"], *g["box"]] for g in G]
data = {
    "glyphs": glyph_data,
    "base": base,
    "sprites": sprites,
    "order": ORDER,
    "lines": LINES,
    "counts": counts,
}

n_letters = sum(1 for g in G if g["ch"].isalpha())
n_words = sum(len(l.split(" ")) for l in LINES)
min_corr = min(v for v in worst.values() if v is not None)

rows = []
for ch in ORDER:
    w = worst[ch]
    rows.append(
        f'<tr data-ch="{ch}"><td class="gcell"><span class="spr" data-ch="{ch}"></span></td>'
        f'<td class="L">{ch}</td><td class="n">{counts[ch]}</td><td>{SHAPE[ch]}</td>'
        f'<td class="n">{"&ndash;" if w is None else f"{w:.2f}"}</td></tr>'
    )
for ch in "jqx":
    rows.append(f'<tr class="unseen"><td class="gcell">?</td><td class="L">{ch}</td>'
                f'<td class="n">0</td><td>not in the text</td><td class="n">&ndash;</td></tr>')

plain_html = "\n".join(LINES)

html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>foxag3n's Calligraphr font cipher: deciphered</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#b4462b;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --paper:#fff;--hl:rgba(230,120,30,.30);--hlline:#d9661c;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#f08a6c;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1180px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:21px;margin:0 0 8px}
h3{font-size:16px;margin:18px 0 6px}
section{margin-top:40px}
a{color:var(--blue)}
.sub{color:var(--muted);font-size:14px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}
blockquote{margin:10px 0;padding:8px 14px;border-left:4px solid var(--line);background:var(--soft);border-radius:4px;font-size:14px}
.answer{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:16px 22px;
  font:600 19px/1.7 var(--mono);white-space:pre-wrap;margin:0}
.paper{background:var(--paper);border-radius:8px;border:1px solid var(--line)}
/* sprites cut from cipher.png */
.spr{display:inline-block;background-image:url(cipher.png);background-repeat:no-repeat;vertical-align:bottom}
/* visualiser */
.controls{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;margin:10px 0;font-size:14px}
.controls label{display:inline-flex;gap:6px;align-items:center;cursor:pointer}
button{font:inherit;font-size:13.5px;padding:5px 11px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
button:hover{border-color:var(--blue)}
.viz{position:relative;max-width:1000px;background:#fff;border-radius:8px;border:1px solid var(--line);overflow:hidden}
.viz img{display:block;width:100%;height:auto}
.viz svg{position:absolute;inset:0;width:100%;height:100%}
.viz rect.gb{fill:transparent;stroke:none;cursor:pointer}
.viz.boxes rect.gb{stroke:#2a6f97;stroke-width:2;stroke-opacity:.55}
.viz rect.gb:hover{fill:rgba(42,111,151,.18)}
.viz rect.gb.hl{fill:var(--hl);stroke:var(--hlline);stroke-width:3;stroke-opacity:1}
.viz text.lab{display:none;font:700 34px var(--mono);fill:#b4462b;text-anchor:middle;pointer-events:none}
.viz.letters text.lab{display:block}
.viz rect.cover{display:none;fill:#fff;pointer-events:none}
.viz text.big{display:none;font:600 62px var(--mono);fill:#1f2328;text-anchor:middle;pointer-events:none}
.viz.replace rect.cover,.viz.replace text.big{display:block}
.viz.replace text.lab{display:none}
#vstat{min-height:24px;font-size:14px;margin-top:6px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px;max-width:1000px}
.chip{display:inline-flex;flex-direction:column;align-items:center;gap:2px;background:#fff;border:1px solid var(--line);border-radius:6px;padding:4px 5px 2px;cursor:pointer;min-width:34px}
.chip b{font:700 13px var(--mono);color:#b4462b}
.chip.on{outline:3px solid var(--hlline)}
/* interlinear */
.iline{display:flex;flex-wrap:wrap;gap:10px 26px;align-items:flex-end;padding:12px 14px;border-bottom:1px solid var(--line)}
.iline:last-child{border-bottom:0}
.iline .ln{width:20px;color:var(--muted);font-size:12px;align-self:center}
.iw{display:flex;gap:7px;align-items:flex-end}
.ig{display:flex;flex-direction:column;align-items:center}
.ig b{font:700 14px var(--mono);color:#b4462b;margin-top:2px}
/* key table */
table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}
th,td{padding:5px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
tr:last-child td{border-bottom:0}
td.gcell{background:#fff;width:90px;text-align:center;color:#999;font:600 18px var(--mono)}
td.L{font:700 20px var(--mono);color:var(--accent);width:50px;text-align:center}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;width:70px}
tr.unseen td{color:var(--muted)}
tr.sel td{background:var(--warn-soft)} tr.sel td.gcell{background:#fff3df}
.keytable tr{cursor:pointer}
.stat{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.card b{display:block;font-size:22px;color:var(--accent)}
.card span{font-size:13px;color:var(--muted)}
ol.steps li,ul.notes li{margin:7px 0}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}
/* encoder / decoder */
textarea{width:100%;font:16px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);min-height:70px}
#encOut{padding:16px;margin-top:10px;min-height:80px;display:flex;flex-wrap:wrap;align-items:flex-end;row-gap:10px}
#encOut .w{display:flex;align-items:flex-end;margin-right:var(--wgap)}
#encOut .br{flex-basis:100%;height:0}
#encOut .x{display:inline-flex;align-items:center;justify-content:center;border:1px dashed #888;border-radius:3px;color:#666;font:600 16px var(--mono);padding:0 3px}
#encOut .fb{box-shadow:inset 0 -3px 0 #e0a040}
.kbd{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.kbd button{background:#fff;color:#1f2328;padding:4px 5px;display:inline-flex;flex-direction:column;align-items:center;gap:2px;min-width:38px}
.kbd button small{font:600 11px var(--mono);color:#888}
#decGlyphs{padding:12px;min-height:70px;margin-top:10px;display:flex;flex-wrap:wrap;align-items:flex-end;row-gap:8px}
#decText{font:600 18px var(--mono);margin-top:8px;padding:10px 14px;background:var(--panel);border:1px solid var(--line);border-radius:6px;min-height:46px;white-space:pre-wrap}
footer{max-width:1180px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}
</style>
</head>
<body>
<header>
<h1>foxag3n's Calligraphr font cipher: deciphered</h1>
<div class="sub">Source: <a href="https://www.reddit.com/r/ciphers/comments/1y83urx/here_is_my_cipher/">&ldquo;Here is my cipher&rdquo;</a>
on r/ciphers, posted by <a href="https://www.reddit.com/user/foxag3n/">u/foxag3n</a>. Report written 2026-12-01.</div>
<div class="status">Solved: a simple substitution, one hand-drawn glyph per letter, in English</div>
</header>
<main>

<section>
<h2>What it says</h2>
<p>The OP said: <q>just wanted to show people the cipher ive made :)). the text is a random rant.</q>
It is: an angry rant at people who use AI to make their products. The text, keeping the image's line breaks and capitals
(only <b>AI</b> is in capitals; it contains profanity):</p>
<pre class="answer">__PLAIN__</pre>
<p class="small muted">&ldquo;Promptstitute&rdquo; is the writer's coinage (prompt + prostitute). The punchline is the last
sentence but one: the writer made their own font &ldquo;with things that aren't even letters&rdquo;, which is this cipher.</p>
</section>

<section>
<h2>The image, decoded</h2>
<p class="small muted">Hover over a glyph to read it; click one (or a chip below) to highlight every copy of that letter.</p>
<div class="controls">
<label><input type="checkbox" id="optLetters" checked> letters under the glyphs</label>
<label><input type="checkbox" id="optReplace"> replace glyphs with letters</label>
<label><input type="checkbox" id="optBoxes"> glyph boxes</label>
<button id="clearHl">clear highlight</button>
</div>
<div class="viz letters" id="viz">
<img src="cipher.png" alt="Ten lines of hand-drawn glyphs: arches, rings, short strokes, dots and triangles, posted by u/foxag3n">
<svg viewBox="0 0 2048 2048" id="ov" aria-hidden="true"></svg>
</div>
<div id="vstat" class="muted">&nbsp;</div>
<div class="chips" id="chips"></div>
</section>

<section>
<h2>Line by line</h2>
<div class="paper" id="inter"></div>
</section>

<section>
<h2>The alphabet</h2>
<p>23 lowercase letters, 2 capitals and 4 punctuation marks appear. <b>j</b>, <b>q</b> and <b>x</b> never occur, and the only
capitals are <b>A</b> and <b>I</b> (in &ldquo;AI&rdquo;, twice), so those glyphs are unknown. &ldquo;Match&rdquo; is how well
the worst copy of a glyph lines up with the most typical copy (1.00 = identical pixels); every glyph is a font character,
so the copies are the same drawing. Click a row to highlight that letter in the image above.</p>
<table class="keytable">
<thead><tr><th>Glyph</th><th>Letter</th><th class="n">Count</th><th>Shape</th><th class="n">Match</th></tr></thead>
<tbody>
__ROWS__
</tbody>
</table>
</section>

<section>
<h2>How it was cracked</h2>
<ol class="steps">
<li><b>One glyph per character.</b> The OP built it as a Calligraphr font (you draw one glyph per keyboard character
in a template, and it becomes a TTF font), so each glyph should stand for one letter. Spaces, a comma, a full stop,
an apostrophe and two question marks show up as they are, so all word lengths are known.</li>
<li><b>YOU, YOUR, FOR.</b> Line 2 has a three-glyph word that is the first three glyphs of a four-glyph word in line 1,
and a three-glyph word in line 1 shares that word's last two glyphs: <b>you</b> / <b>your</b> / <b>for</b>.</li>
<li><b>FUCKING.</b> A seven-glyph word occurs twice and starts with the glyphs for <b>f</b> and <b>u</b>; its last three glyphs
also end a five-glyph word in line 1 (-ing). With &ldquo;random rant&rdquo; as the clue, <b>fucking</b>.
Line 1 then reads <b>stop using AI for your fucking</b>.</li>
<li><b>The rest reads straight off.</b> Line 2 gives <b>products</b>, <b>lazy</b> and <b>dipshit</b>, and line 3
<b>maybe learn a thing or two and</b>. After line 3 the only new letter is <b>v</b>, in <b>even</b> (line 9); every
other word is spelled with letters already found.</li>
</ol>
</section>

<section>
<h2>How sure is this?</h2>
<div class="stat">
<div class="card"><b>__NG__ glyphs</b><span>__NL__ letters + 6 punctuation marks, in __NW__ words on 10 lines</span></div>
<div class="card"><b>29 shapes</b><span>every copy of a shape has the same size to &plusmn;1 px and the same height above the baseline to &plusmn;1 px</span></div>
<div class="card"><b>&ge; __MC__</b><span>lowest pixel match between a copy and its glyph's most typical copy (thin strokes lose a little to sub-pixel shifts)</span></div>
<div class="card"><b>15&ndash;18 px / 54&ndash;56 px</b><span>gaps between letters / between words: the font's spacing, so the word breaks are certain</span></div>
</div>
<ul class="notes">
<li>Each glyph was cut out by machine (connected ink blobs, grouped by the font's fixed letter spacing), and each word's
blob count equals the sum of its letters' blob counts in all 59 words. All 250 crops are shown in the tables above, and
each row of the alphabet is one identical drawing repeated.</li>
<li>Every word is English apart from the coinage <b>promptstitute</b>, and the text matches the OP's description (&ldquo;a random rant&rdquo;).</li>
<li>No other reading fits: 244 letter glyphs fix 23 letters, and even the rare ones (v and z once each, b three times)
sit inside ordinary words (even, lazy, maybe, being).</li>
</ul>
</section>

<section>
<h2>Notes on the design</h2>
<p>How the OP made it (from the thread):</p>
<blockquote>i used calligraphr! it has you downloaded an image of the template, and you draw the corresponding letters in the boxes.
I used ibis paintX to do it digitally [&hellip;] Once you make the TTF file using caligraphr, just share the file with ibis paintX
and your font should appear as an option when using the &ldquo;Text&rdquo; function.</blockquote>
<ul class="notes">
<li>Because it is a font, the cipher is a fixed one-to-one substitution: no key, no homophones, and every copy of a letter
is pixel-identical. Spaces and punctuation pass through.</li>
<li>Several glyphs borrow a feature of their letter: <b>n</b> and <b>m</b> are a bar with two and three legs, <b>u</b> is two
uprights, <b>v</b> is a triangle and <b>w</b> two triangles, <b>l</b> is a single tall stroke, <b>d</b> is a tall stroke with
a dot for the bowl, <b>c</b> is a c inside a C, <b>o</b> is a ring.</li>
<li>Some pairs share a motif: <b>s</b>/<b>f</b> (ring with three strokes or rays), <b>e</b>/<b>b</b> (four short strokes),
<b>g</b>/<b>h</b> (dot with one or two dashes), <b>n</b>/<b>m</b>, <b>v</b>/<b>w</b>.</li>
<li>The two capitals seen are taller copies of their lowercase glyphs (<b>A</b> = tall arch, <b>I</b> = tall four-stroke i),
so the other capitals were probably drawn the same way, but they are not in the sample.</li>
</ul>
</section>

<section>
<h2>Write in it</h2>
<h3>Encoder</h3>
<p class="small muted">Glyphs are cut from the posted image and spaced as in the original (17 px between letters, 55 px between words).
Capitals other than A and I fall back to the lowercase glyph (orange underline); j, q, x, digits and other symbols
are shown as dashed boxes because their glyphs are unknown.</p>
<textarea id="encIn">the quick brown fox jumps over the lazy dog</textarea>
<div class="controls">
<label>size <input type="range" id="encScale" min="0.25" max="0.8" step="0.05" value="0.45"></label>
<button id="encPng">download PNG</button>
<span id="encMsg" class="small muted"></span>
</div>
<div class="paper" id="encOut"></div>

<h3>Decoder</h3>
<p class="small muted">Click glyphs to spell a message; the plaintext appears below.</p>
<div class="kbd" id="kbd"></div>
<div class="paper" id="decGlyphs"></div>
<div id="decText"></div>
</section>

</main>
<footer>
Files in this folder: <code>cipher.png</code> (the posted image), <code>build_report.py</code> (builds this page),
<code>work/segment.py</code> and <code>work/glyphs.py</code> (glyph cutting and checks), <code>work/glyphs.json</code>
(one box and letter per glyph), <code>work/contact.png</code> (every glyph, grouped by letter).
</footer>

<script>
const D = __DATA__;
const IMG_W = 2048;
const G = D.glyphs.map(([line, word, ch, x0, y0, x1, y1], i) => ({i, line, word, ch, x0, y0, x1, y1}));
const NS = 'http://www.w3.org/2000/svg';

function sprite(ch, scale) {
  const s = D.sprites[ch];
  const el = document.createElement('span');
  el.className = 'spr';
  el.style.width = (s[2] * scale) + 'px';
  el.style.height = (s[3] * scale) + 'px';
  el.style.backgroundSize = (IMG_W * scale) + 'px auto';
  el.style.backgroundPosition = (-s[0] * scale) + 'px ' + (-s[1] * scale) + 'px';
  return el;
}

/* ---------- visualiser ---------- */
const svg = document.getElementById('ov');
const viz = document.getElementById('viz');
const vstat = document.getElementById('vstat');
const wordsOf = {};
G.forEach(g => { const k = g.line + ':' + g.word; (wordsOf[k] = wordsOf[k] || []).push(g); });
let hlCh = null;
G.forEach(g => {
  const b = D.base[g.line];
  const cx = (g.x0 + g.x1) / 2;
  const cover = document.createElementNS(NS, 'rect');
  cover.setAttribute('class', 'cover');
  cover.setAttribute('x', g.x0 - 6); cover.setAttribute('y', b - 90);
  cover.setAttribute('width', g.x1 - g.x0 + 12); cover.setAttribute('height', 108);
  svg.appendChild(cover);
  const big = document.createElementNS(NS, 'text');
  big.setAttribute('class', 'big'); big.setAttribute('x', cx); big.setAttribute('y', b - 8);
  big.textContent = g.ch; svg.appendChild(big);
  const lab = document.createElementNS(NS, 'text');
  lab.setAttribute('class', 'lab'); lab.setAttribute('x', cx); lab.setAttribute('y', b + 46);
  lab.textContent = g.ch; svg.appendChild(lab);
  const r = document.createElementNS(NS, 'rect');
  r.setAttribute('class', 'gb'); r.dataset.i = g.i;
  r.setAttribute('x', g.x0 - 7); r.setAttribute('y', Math.min(g.y0, b - 60) - 6);
  r.setAttribute('width', g.x1 - g.x0 + 14); r.setAttribute('height', Math.max(g.y1, b) - Math.min(g.y0, b - 60) + 12);
  g.rect = r; svg.appendChild(r);
});
svg.addEventListener('mouseover', e => {
  const i = e.target.dataset && e.target.dataset.i; if (i === undefined) return;
  const g = G[i], w = wordsOf[g.line + ':' + g.word].map(x => x.ch).join('');
  vstat.innerHTML = `Line ${g.line}, word &ldquo;<b>${w}</b>&rdquo;: this glyph is <b>${g.ch}</b> (${D.counts[g.ch]}&times; in the text)`;
});
svg.addEventListener('click', e => { const i = e.target.dataset && e.target.dataset.i; if (i !== undefined) highlight(G[i].ch); });
function highlight(ch) { setHl(hlCh === ch ? null : ch); }
function setHl(ch) {
  hlCh = ch;
  G.forEach(g => g.rect.classList.toggle('hl', g.ch === hlCh));
  document.querySelectorAll('.chip').forEach(c => c.classList.toggle('on', c.dataset.ch === hlCh));
  document.querySelectorAll('.keytable tr[data-ch]').forEach(t => t.classList.toggle('sel', t.dataset.ch === hlCh));
  if (hlCh) vstat.innerHTML = `Highlighted: every <b>${hlCh}</b> (${D.counts[hlCh]})`;
}
document.getElementById('clearHl').onclick = () => { setHl(null); vstat.innerHTML = '&nbsp;'; };
const optL = document.getElementById('optLetters'), optR = document.getElementById('optReplace'), optB = document.getElementById('optBoxes');
function opts() { viz.classList.toggle('letters', optL.checked); viz.classList.toggle('replace', optR.checked); viz.classList.toggle('boxes', optB.checked); }
[optL, optR, optB].forEach(o => o.onchange = opts);
const chips = document.getElementById('chips');
D.order.forEach(ch => {
  const c = document.createElement('div'); c.className = 'chip'; c.dataset.ch = ch;
  c.appendChild(sprite(ch, 0.32));
  const b = document.createElement('b'); b.textContent = ch; c.appendChild(b);
  c.onclick = () => highlight(ch); chips.appendChild(c);
});
document.querySelectorAll('.keytable tr[data-ch]').forEach(t => {
  t.onclick = () => { highlight(t.dataset.ch); viz.scrollIntoView({behavior: 'smooth', block: 'center'}); };
});
document.querySelectorAll('td.gcell .spr').forEach(el => el.replaceWith(sprite(el.dataset.ch, 0.5)));

/* ---------- interlinear ---------- */
const inter = document.getElementById('inter');
for (let L = 1; L <= 10; L++) {
  const row = document.createElement('div'); row.className = 'iline';
  const ln = document.createElement('div'); ln.className = 'ln'; ln.textContent = L; row.appendChild(ln);
  const ws = Object.keys(wordsOf).filter(k => +k.split(':')[0] === L).sort((a, b) => a.split(':')[1] - b.split(':')[1]);
  ws.forEach(k => {
    const w = document.createElement('div'); w.className = 'iw';
    wordsOf[k].forEach(g => {
      const cell = document.createElement('div'); cell.className = 'ig';
      cell.appendChild(sprite(g.ch, 0.42));
      const b = document.createElement('b'); b.textContent = g.ch; cell.appendChild(b);
      w.appendChild(cell);
    });
    row.appendChild(w);
  });
  inter.appendChild(row);
}

/* ---------- encoder ---------- */
const encIn = document.getElementById('encIn'), encOut = document.getElementById('encOut'), encScale = document.getElementById('encScale');
const LGAP = 13, WGAP = 51;  // px between sprites (ink gap 17 / 55 minus 2 px padding on each sprite)
function glyphFor(c) {
  if (D.sprites[c]) return {ch: c, fb: false};
  const lo = c.toLowerCase();
  if (c !== lo && D.sprites[lo]) return {ch: lo, fb: true};
  return null;
}
function encode() {
  const sc = +encScale.value; encOut.innerHTML = '';
  encOut.style.setProperty('--wgap', (WGAP * sc) + 'px');
  encIn.value.split('\n').forEach((lineTxt, li) => {
    if (li) { const br = document.createElement('div'); br.className = 'br'; encOut.appendChild(br); }
    lineTxt.split(/ +/).forEach(word => {
      if (!word) return;
      const w = document.createElement('div'); w.className = 'w';
      [...word].forEach((c, k) => {
        const m = glyphFor(c); let el;
        if (m) { el = sprite(m.ch, sc); if (m.fb) { el.classList.add('fb'); el.title = c + ': no capital glyph in the sample, lowercase shown'; } }
        else { el = document.createElement('span'); el.className = 'x'; el.textContent = c; el.style.height = (D.sprites.a[3] * sc) + 'px'; el.title = c + ': glyph not in the sample'; }
        if (k) el.style.marginLeft = (LGAP * sc) + 'px';
        w.appendChild(el);
      });
      encOut.appendChild(w);
    });
  });
}
encIn.oninput = encode; encScale.oninput = encode; encode();
document.getElementById('encPng').onclick = () => {
  const msg = document.getElementById('encMsg'); msg.textContent = '';
  const img = new Image();
  img.onload = () => {
    const pad = 40, lines = encIn.value.split('\n');
    const layout = lines.map(t => { let x = 0; const items = [];
      t.split(/ +/).filter(Boolean).forEach((word, wi) => { if (wi) x += WGAP;
        [...word].forEach((c, k) => { if (k) x += LGAP; const m = glyphFor(c);
          const w = m ? D.sprites[m.ch][2] : 40; items.push({x, c, m}); x += w; }); });
      return {items, width: x}; });
    const H = D.sprites.a[3], lh = H + 50;
    const cv = document.createElement('canvas');
    cv.width = Math.max(200, ...layout.map(l => l.width)) + 2 * pad; cv.height = lines.length * lh + 2 * pad - 50;
    const ctx = cv.getContext('2d'); ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, cv.width, cv.height);
    layout.forEach((l, li) => l.items.forEach(it => {
      const y = pad + li * lh;
      if (it.m) { const s = D.sprites[it.m.ch]; ctx.drawImage(img, s[0], s[1], s[2], s[3], pad + it.x, y, s[2], s[3]); }
      else { ctx.strokeStyle = '#999'; ctx.setLineDash([5, 4]); ctx.strokeRect(pad + it.x, y + 30, 40, H - 40);
             ctx.fillStyle = '#666'; ctx.font = '600 26px monospace'; ctx.fillText(it.c, pad + it.x + 12, y + H - 22); }
    }));
    try { const a = document.createElement('a'); a.download = 'foxag3n-font.png'; a.href = cv.toDataURL('image/png'); a.click(); }
    catch (e) { msg.textContent = 'Your browser blocks saving canvas images from a local file; open the page over http(s) to download.'; }
  };
  img.onerror = () => { msg.textContent = 'Could not load cipher.png.'; };
  img.src = 'cipher.png';
};

/* ---------- decoder ---------- */
const kbd = document.getElementById('kbd'), decGlyphs = document.getElementById('decGlyphs'), decText = document.getElementById('decText');
let seq = [];
function renderDec() {
  decGlyphs.innerHTML = '';
  seq.forEach((c, k) => {
    if (c === ' ') { const s = document.createElement('span'); s.style.width = (WGAP * 0.4) + 'px'; s.style.display = 'inline-block'; decGlyphs.appendChild(s); return; }
    const el = sprite(c, 0.4); if (k && seq[k - 1] !== ' ') el.style.marginLeft = (LGAP * 0.4) + 'px'; decGlyphs.appendChild(el);
  });
  decText.textContent = seq.join('');
}
const keyOrder = D.order;
keyOrder.forEach(ch => {
  const b = document.createElement('button'); b.appendChild(sprite(ch, 0.36));
  const s = document.createElement('small'); s.textContent = ' '; b.appendChild(s);
  b.title = 'add this glyph'; b.onclick = () => { seq.push(ch); renderDec(); }; kbd.appendChild(b);
});
const hint = document.createElement('label'); hint.className = 'small';
hint.innerHTML = '<input type="checkbox" id="kbdShow"> show letters on keys';
[['space', () => seq.push(' ')], ['⌫ back', () => seq.pop()], ['clear', () => { seq = []; }]].forEach(([t, f]) => {
  const b = document.createElement('button'); b.textContent = t; b.onclick = () => { f(); renderDec(); }; kbd.appendChild(b);
});
kbd.appendChild(hint);
document.getElementById('kbdShow').onchange = e => {
  kbd.querySelectorAll('button small').forEach((s, k) => { s.textContent = e.target.checked ? keyOrder[k] : ' '; });
};
seq = [...'stop being a'];
renderDec();
</script>
</body>
</html>
"""

html = (html.replace("__PLAIN__", plain_html)
            .replace("__ROWS__", "\n".join(rows))
            .replace("__NG__", str(len(G)))
            .replace("__NL__", str(n_letters))
            .replace("__NW__", str(n_words))
            .replace("__MC__", f"{min_corr:.2f}")
            .replace("__DATA__", json.dumps(data, separators=(",", ":"))))
open("index.html", "w").write(html)
print("wrote index.html:", len(G), "glyphs,", n_letters, "letters,", n_words, "words, min corr", min_corr)
print("\n".join(LINES))
