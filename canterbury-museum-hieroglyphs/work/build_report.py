#!/usr/bin/env python3
"""Build ../index.html for the Canterbury Museum hieroglyph speech bubble.
Run from the report folder:  python3 work/build_report.py"""
import json, os, re, html, sys
sys.path.insert(0, os.path.dirname(__file__))
from glyph_boxes import WORDS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------------------------------------------------------------- sign data
SIGNS = {  # code: gardiner, codepoint, name, alphabet value(s), David W chart, Egyptological value
 'R': ('M17', 0x131CB, 'flowering reed', 'I or E (two together = Y)', 'E', 'i (yod)'),
 'K': ('V31', 0x133A1, 'basket with handle', 'K or hard C', 'K (also X)', 'k'),
 'S': ('S29', 0x132F4, 'folded cloth', 'S', 'C', 's'),
 'M': ('G17', 0x13153, 'owl', 'M', 'M', 'm'),
 'A': ('G1', 0x1313F, 'Egyptian vulture', 'A', 'A', 'ꜣ (aleph)'),
 'O': ('V4', 0x1336F, 'lasso', 'O', 'O (drawn as a looped cord)', 'wꜣ (two consonants)'),
 'W': ('G43', 0x13171, 'quail chick', 'U or W', 'V, W', 'w'),
 'T': ('X1', 0x133CF, 'bread loaf', 'T', 'T', 't'),
 'L': ('E23', 0x130ED, 'lying lion', 'L', 'L', 'rw (L only in late foreign names)'),
 'P': ('Q3', 0x132AA, 'stool', 'P', 'P', 'p'),
 'Q': ('N29', 0x1320E, 'sandy hill slope', 'Q', 'Q', 'q (ḳ)'),
 'N': ('N35', 0x13216, 'water ripple', 'N', 'N', 'n'),
 'H': ('O4', 0x13254, 'reed shelter (courtyard)', 'H', 'H', 'h'),
}
ORDER = 'RKSMAOWTLPQNH'
BART = 'ABCCD EFCGH FIJFJC GEGKIL JFJCIE MINJ MIC OGENCPK'.split()
DEFAULT = {'R': 'I', 'K': 'C', 'S': 'S', 'M': 'M', 'A': 'A', 'O': 'O', 'W': 'U', 'T': 'T', 'L': 'L', 'P': 'P', 'Q': 'Q', 'N': 'N', 'H': 'H'}

codes = [''.join(c for c, _ in w) for w in WORDS]
assert [len(c) for c in codes] == [len(b) for b in BART]
bart_of = {}
for cw, bw in zip(codes, BART):
    for c, b in zip(cw, bw):
        bart_of.setdefault(c, set()).add(b)
counts = {c: sum(w.count(c) for w in codes) for c in ORDER}
reading = ' '.join(''.join(DEFAULT[c] for c in w) for w in codes)

glyphs_js = []
for wi, w in enumerate(WORDS):
    for gi, (c, (x0, y0, x1, y1)) in enumerate(w):
        glyphs_js.append({'w': wi, 'i': gi, 'c': c, 'b': BART[wi][gi],
                          'x': round(x0 / 960 * 100, 3), 'y': round(y0 / 540 * 100, 3),
                          'ww': round((x1 - x0) / 960 * 100, 3), 'hh': round((y1 - y0) / 540 * 100, 3)})

R = json.load(open(os.path.join(HERE, 'battery_results.json')))
stream = open(os.path.join(HERE, 'stream_results.txt')).read()
fstats = json.JSONDecoder().raw_decode(open(os.path.join(HERE, 'filler_stats.txt')).read())[0]
vocab = json.load(open(os.path.join(HERE, 'indesign_filler_vocab.json')))

def esc(s): return html.escape(str(s))
def fmt(n): return f'{n:,}'

# ---------------------------------------------------------------- tables
sign_rows = []
for c in ORDER:
    g, cp, name, val, chart, eg = SIGNS[c]
    sign_rows.append(
        f'<tr><td><img class="sign" src="img/signs/{c}.png" alt="{esc(name)} as painted on the wall"></td>'
        f'<td class="hg">&#x{cp:X};</td><td><code>{c}</code></td><td>{g} {esc(name)}</td>'
        f'<td><b>{esc(val)}</b></td><td>{esc(chart)}</td><td>{esc(eg)}</td>'
        f'<td class="n">{counts[c]}</td><td><code>{"/".join(sorted(bart_of[c]))}</code></td></tr>')

line_rows = []
for wi, (cw, bw) in enumerate(zip(codes, BART)):
    hg = ''.join(chr(SIGNS[c][1]) for c in cw)
    alts = ''.join({'R': '[I/E]', 'K': '[C/K]', 'W': '[U/W]'}.get(c, DEFAULT[c]) for c in cw)
    line_rows.append(f'<tr><td class="n">{wi+1}</td><td class="hg">{hg}</td><td><code>{cw}</code></td>'
                     f'<td><code>{bw}</code></td><td><b class="mono">{"".join(DEFAULT[c] for c in cw)}</b></td>'
                     f'<td class="mono small">{esc(alts)}</td></tr>')

def vocab_hits(words):
    out = []
    for w in words:
        out.append(f'<code>{w}</code>&nbsp;×{vocab.get(w, 0)}')
    return ', '.join(out)

filler_rows = [
    ('MAIOS', 'exact', vocab_hits(['maios', 'maiossimus']), 'Not a Latin word (absent from 2.1 M letters of Gutenberg Latin); a stock InDesign filler word.'),
    ('QUI', 'exact', vocab_hits(['qui', 'que']), 'Real Latin and the commonest filler words.'),
    ('QUNT', 'one letter off', vocab_hits(['quunt', 'quuntem']), 'Filler "quunt" with one U.'),
    ('COMNIHL', 'one letter off', vocab_hits(['comnihil', 'comnihi', 'omnihil']), 'Filler "comnihil" without the second I.'),
    ('AUTATI', 'one letter off', vocab_hits(['autat', 'autatem']), ''),
    ('TATIUM', 'word ending', vocab_hits(['doluptatium', 'cuptatium']), 'OMOLUP + TATIUM read together look like the filler\'s "…luptatium / moluptatur" family.'),
    ('ICIIS', 'word ending', vocab_hits(['officiis']), ''),
    ('OMOLUP', 'word piece', vocab_hits(['moluptatur', 'moluptatusam']), ''),
]
frows = ''.join(f'<tr><td><b class="mono">{a}</b></td><td>{b}</td><td>{c}</td><td class="small">{esc(d)}</td></tr>' for a, b, c, d in filler_rows)

csp_rows = ''.join(f'<tr><td>{esc(k)}</td><td class="mono small">{v["candidates_per_word"]}</td><td class="n">{v["solutions"]}</td></tr>'
                   for k, v in R['csp'].items())
scan_rows = ''.join(f'<tr><td>{esc(k)}</td><td class="n">{fmt(v["tokens"])}</td><td class="n">{fmt(v["length_matched_windows"])}</td><td class="n">{v["consistent_windows"]}</td></tr>'
                    for k, v in R['scan'].items())
srows = []
cur = ''
for line in stream.strip().split('\n'):
    if line.startswith('glyphs '):
        cur = 'word 1 = 5 signs' if 'RKRR' in line else 'reed pair = one Y sign'
        continue
    if line.startswith('control'):
        continue
    name, rest = line.split(' ', 1)
    m = re.search(r'letters (\d+) windows (\d+) consistent (\d+)', rest)
    srows.append(f'<tr><td>{esc(name)}</td><td>{cur}</td><td class="n">{fmt(int(m.group(1)))}</td><td class="n">{m.group(3)}</td></tr>')
ctl = [l for l in stream.split('\n') if l.startswith('control')][0]
ctl_ok = 'hit 1234567' in ctl

# ---------------------------------------------------------------- page
page = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Canterbury Museum hieroglyph speech bubble – analysis</title>
<style>
@font-face{font-family:"NotoHiero";src:url("fonts/noto-egyptian-subset.woff2") format("woff2");}
:root{
  --bg:#fbfaf7; --panel:#ffffff; --ink:#1f2328; --muted:#667085; --line:#e5e1d8; --soft:#f3f0e8;
  --accent:#9a5b13; --accent-soft:#f7ead6;
  --good:#2f7d4f; --good-soft:#e1f1e7; --bad:#b42318; --bad-soft:#fbe4e1; --warn:#a16207; --warn-soft:#fbefd0;
  --hl:#257de0; --hl-soft:rgba(37,125,224,.18);
  --mono: ui-monospace,"SF Mono",Menlo,Consolas,monospace;
}
@media (prefers-color-scheme: dark){
  :root{ --bg:#14171a; --panel:#1b1f23; --ink:#e6e8ea; --muted:#9aa4af; --line:#2c333a; --soft:#22272c;
    --accent:#e0a458; --accent-soft:#3a2d1c;
    --good:#6cc08b; --good-soft:#1c3025; --bad:#f0827a; --bad-soft:#3a2120; --warn:#e0b050; --warn-soft:#3a3018;
    --hl:#5aa2f0; --hl-soft:rgba(90,162,240,.25); }
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header{padding:28px 24px 8px;max-width:1100px;margin:0 auto}
h1{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}
h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px}
h3{font-size:16px;margin:22px 0 6px}
p{margin:6px 0 10px}
a{color:var(--accent)}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin:10px 0 0}
nav{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
nav .in{max-width:1100px;margin:0 auto;padding:8px 24px;display:flex;gap:16px;flex-wrap:wrap;font-size:13px}
nav a{color:var(--muted);text-decoration:none} nav a:hover{color:var(--accent)}
main{max-width:1100px;margin:0 auto;padding:0 24px 80px}
section{margin-top:40px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-top:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card b.k{display:block;font-size:12.5px;color:var(--accent);text-transform:uppercase;letter-spacing:.04em;margin-bottom:2px}
.muted{color:var(--muted)} .small{font-size:13px}
table{border-collapse:collapse;width:100%;font-size:13.5px;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden}
th,td{padding:6px 9px;text-align:left;border-bottom:1px solid var(--line);vertical-align:middle}
th{background:var(--soft);font-weight:600;font-size:12.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
tr:last-child td{border-bottom:0}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
code,.mono{font-family:var(--mono)}
code{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:12.5px;overflow-wrap:anywhere}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:10px 0}
.callout{border-left:4px solid var(--accent);background:var(--accent-soft);border-radius:0 8px 8px 0;padding:10px 14px;margin:12px 0}
blockquote{margin:10px 0;padding:10px 14px;border-left:4px solid var(--hl);background:var(--panel);border-radius:0 8px 8px 0}
blockquote footer{font-size:13px;color:var(--muted);margin-top:4px}
figure{margin:0} figcaption{font-size:13px;color:var(--muted);margin-top:4px}
figure img{max-width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;margin-top:10px}
.hg{font-family:"NotoHiero","Noto Sans Egyptian Hieroglyphs",serif;font-size:28px;line-height:1.2;white-space:nowrap}
img.sign{height:44px;width:auto;display:block;border-radius:4px}
.reading{font-family:var(--mono);font-size:22px;letter-spacing:.06em;font-weight:700;margin:6px 0}
.ok{color:var(--good);font-weight:600} .no{color:var(--bad);font-weight:600}
/* visualizer */
.viz{position:relative;max-width:960px;margin-top:10px;border-radius:8px;overflow:hidden;border:1px solid var(--line)}
.viz img{display:block;width:100%;height:auto}
.gbox{position:absolute;border:1.5px solid transparent;border-radius:3px;cursor:pointer}
.gbox:hover{border-color:var(--hl);background:var(--hl-soft)}
.gbox.sel{border-color:var(--hl);background:var(--hl-soft)}
.gbox .lab{position:absolute;left:50%;transform:translateX(-50%);bottom:-1.45em;font:700 12px/1 var(--mono);color:#b42318;background:rgba(255,255,255,.85);padding:1px 3px;border-radius:3px;display:none;white-space:nowrap}
.viz.labels .gbox .lab{display:block}
.controls{display:flex;gap:14px;flex-wrap:wrap;align-items:center;margin:8px 0;font-size:14px}
.controls label{display:flex;gap:5px;align-items:center}
#tip{min-height:3.2em}
textarea,input[type=text],select{font:14px var(--mono);width:100%;padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}
.out{background:var(--soft);border-radius:6px;padding:10px;margin-top:8px;overflow-wrap:anywhere}
.out .hg{white-space:normal}
.miss{color:var(--bad);text-decoration:underline wavy}
.tag{display:inline-block;font-size:11.5px;border-radius:4px;padding:0 5px;margin-left:4px}
.tag.ex{background:var(--good-soft);color:var(--good)} .tag.ne{background:var(--warn-soft);color:var(--warn)} .tag.none{background:var(--bad-soft);color:var(--bad)}
</style>
</head>
<body>
<header>
<h1>Canterbury Museum hieroglyph speech bubble
<span class="sub">A wall text in the Egypt gallery, photographed on a school-holiday “mystery night”: is it a cipher, or just decoration?</span></h1>
<div class="status">Explained: not a cipher. The signs spell nonsense placeholder “Latin” in the modern write-your-name hieroglyph alphabet.</div>
</header>
<nav><div class="in">
<a href="#summary">Summary</a><a href="#viz">Visualizer</a><a href="#transcription">Transcription</a><a href="#bart">vs. Bart’s transcription</a>
<a href="#filler">Why it’s filler</a><a href="#battery">Cipher tests</a><a href="#egyptian">Not Egyptian</a><a href="#tools">Encoder / decoder</a><a href="#source">Source & files</a>
</div></nav>
<main>

<section id="summary">
<h2>Summary</h2>
<p>Every one of the 42 signs is a standard <b>uniliteral</b> sign (a sign for one sound) of the kind used on museum “write your name in hieroglyphs” charts. 13 different signs are used.
Read with that alphabet, left to right (the birds face left, so that is the reading direction), the bubble says:</p>
<div class="reading">__READING__</div>
<p class="muted small">The flowering reed can be I or E, the basket K or C, the quail chick U or W. The forms above are the most Latin-looking choices.</p>
<div class="cards">
<div class="card"><b class="k">What it is</b>Pseudo-Latin gibberish. Only <b>QUI</b> is a real word. <b>MAIOS</b> is not Latin, but it is a stock word of Adobe InDesign’s <i>Fill with Placeholder Text</i>. Q is followed by U both times it appears.</div>
<div class="card"><b class="k">What it is not</b>It is not the English caption “I loved my midnight photoshoot, there are so many great choices.” (that has 52 letters, no Q, and needs R, D, G and Y signs the bubble lacks). It is not Egyptian, and it is not a substitution cipher of English or Latin: every test below came back empty, and their planted controls were found.</div>
<div class="card"><b class="k">Most likely story</b>The designer set filler text in a hieroglyph font, or built filler-style words from a few signs, and the English caption below it carries the actual “translation”. Nothing humorous is hidden in it.</div>
</div>
</section>

<section id="viz">
<h2>Visualizer</h2>
<p>Hover over or tap a sign to identify it. Click one to highlight every copy of that sign.</p>
<div class="controls">
<label><input type="checkbox" id="showlab" checked> show letters</label>
<label>labels: <select id="labmode" style="width:auto"><option value="read">alphabet reading</option><option value="code">sign code</option><option value="bart">Bart’s letters</option><option value="eg">Egyptological value</option></select></label>
<label>reed = <select id="reedval" style="width:auto"><option>I</option><option>E</option></select></label>
<label>basket = <select id="basketval" style="width:auto"><option>C</option><option>K</option></select></label>
<label>chick = <select id="chickval" style="width:auto"><option>U</option><option>W</option></select></label>
</div>
<div class="viz labels" id="vizbox"><img src="img/speech-bubble.png" alt="Photo of a white speech bubble on a museum wall with three lines of black hieroglyphs and the English text: I loved my midnight photoshoot, there are so many great choices."></div>
<div class="panel" id="tip">Hover over a sign.</div>
<div class="reading" id="vizreading"></div>
</section>

<section id="transcription">
<h2>Transcription</h2>
<p>The signs were cut out of the photo by their outlines. Word gaps are 32–39 px wide, while gaps inside a word are 0–4 px, so there are clearly <b>8 words of 5, 5, 6, 6, 6, 4, 3 and 7 signs</b>.
Each sign was matched against the Noto Sans Egyptian Hieroglyphs font. The only unusual one is the looped cord with a knot, which is Gardiner <b>V4 “lasso”</b>; modern charts use it for O (<a href="img/noto-v-series.png">the V-series rope signs, for comparison</a>).</p>
<table>
<tr><th>Wall</th><th>Font</th><th>Code</th><th>Gardiner sign</th><th>Alphabet value</th><th>David W chart</th><th>Egyptian value</th><th class="n">Count</th><th>Bart</th></tr>
__SIGNROWS__
</table>
<h3>Word by word</h3>
<table>
<tr><th class="n">#</th><th>Signs</th><th>Codes</th><th>Bart</th><th>Reading</th><th>All alphabet readings</th></tr>
__LINEROWS__
</table>
<p class="small muted">Line 1 = words 1–3, line 2 = words 4–5, line 3 = words 6–8. In word 1 the two reeds after the basket could be one “double reed” sign (Y), giving I-C-Y-S. The tests below were run both ways.</p>
</section>

<section id="bart">
<h2>Comparison with Bart’s transcription</h2>
<p>Bart’s letters <code>ABCCD EFCGH FIJFJC GEGKIL JFJCIE MINJ MIC OGENCPK</code> agree with the sign-by-sign reading everywhere except in three places, where one sign got two letters:</p>
<ul>
<li><b>A = C</b>: the first sign of word 1 is the same flowering reed as Bart’s C.</li>
<li><b>B = O</b>: the basket in word 1 and the first sign of word 8 have the same shape; the word-8 copy is just drawn a little larger.</li>
<li><b>D = H</b>: both words 1 and 2 end in the same folded-cloth sign.</li>
</ul>
<figure style="max-width:720px"><img src="img/bart-split-pairs.png" alt="Side-by-side enlargements: the four reed signs, the two baskets and the two folded-cloth signs, each pair identical in shape"><figcaption>The pairs Bart split, enlarged 8× from the photo. Each pair is the same sign.</figcaption></figure>
<p>Merging those three pairs leaves 13 symbols, which is the same as the sign inventory above. Bart’s note that “the symbol space doesn’t fully match” David W’s chart is also explained. The chart draws the lasso (O) as a loose loop, calls the folded cloth “C” (most charts use it for S), and has no separate quail-chick U. Every wall sign does appear on it, though.</p>
<figure style="max-width:520px"><img src="img/david-w-alphabet-chart.png" alt="Coloured hieroglyph alphabet chart A to Z"><figcaption>David W’s chart. Read with this chart’s values, the bubble gives <code>EKEEC MAEOC AVTATE OMOLVP TATEVM QVNT QVE KOMNEHL</code>, which is the same nonsense.</figcaption></figure>
</section>

<section id="filler">
<h2>Why it reads as placeholder text</h2>
<p>The reading looks like the pseudo-Latin that Adobe InDesign generates with <i>Type › Fill with Placeholder Text</i>. That generator does not repeat “Lorem ipsum dolor sit amet”; it makes up new Latin-sounding words each time.
For comparison, a published Danish government design guide that is full of that filler (<a href="https://mim.dk/media/ybrnfkwy/mim_designguide_nov2023.pdf">mim_designguide_nov2023.pdf</a>) supplied __FTOK__ filler words (__FTYPES__ different words, __FHAPAX__ seen only once):</p>
<table>
<tr><th>Wall word</th><th>Match</th><th>Filler words (count in sample)</th><th>Note</th></tr>
__FROWS__
</table>
<div class="callout"><b>Caveat.</b> The bubble cannot be an unedited 42-letter run of that filler typed in a full A–Z hieroglyph font. In the filler sample, __PMISS__% of letters are R, D, B, F, G, V, X, J, Y or Z, which would need mouth, hand, foot, viper, jar-stand and similar signs. None of those signs is on the wall, and P(none in 42 letters) ≈ __PNONE__. So the words were probably assembled from a limited set of sign images, or edited after typing, which could also be why QUNT and COMNIHL are each one letter short of a filler word. Either way the content is filler, not a message.</div>
</section>

<section id="battery">
<h2>Cipher tests</h2>
<p>The tests treat the 13 signs as unknown symbols, so they do not depend on the alphabet values.</p>
<h3>1 · Simple substitution, dictionary search</h3>
<p>For each word, list every dictionary word with the same repeat pattern (word 1 = x y x x z, word 3 = x y z x z w, and so on), then search for one consistent one-to-one key that covers all 8 words.</p>
<table><tr><th>Dictionary | word-1 form</th><th>Candidates per word</th><th class="n">Keys found</th></tr>__CSP__</table>
<p class="small">Control: an English 8-word sentence with the same word lengths (<i>__CTLTEXT__</i>), enciphered with a random key, gave __CTLN__ keys, including the true key: <span class="ok">__CTLOK__</span>.</p>
<h3>2 · “Font” model, word windows</h3>
<p>Under the more permissive model where several letters may share a sign (a font maps each letter to one sign, e.g. I and E both to the reed), every run of 8 consecutive words with lengths 5-5-6-6-6-4-3-7 was tested in each corpus.</p>
<table><tr><th>Corpus | word-1 form</th><th class="n">Words</th><th class="n">Length-matched windows</th><th class="n">Consistent</th></tr>__SCAN__</table>
<p class="small">This exact sequence of word lengths never occurs in any of these corpora, so the test has little power on its own; test 3 drops the word spaces. Control: a Bible window encoded with a random many-to-one map was found again: <span class="ok">__SCTLOK__</span>.</p>
<h3>3 · “Font” model, ignoring word spaces</h3>
<p>Every 42-letter (or 41-letter) stretch of each corpus was tested.</p>
<table><tr><th>Corpus</th><th>Word 1</th><th class="n">Letters</th><th class="n">Consistent windows</th></tr>__STREAM__</table>
<p class="small">Control: 42 KJV letters at offset 1,234,567, encoded with a random letter→sign map, were found at exactly that offset: <span class="ok">__STREAMCTL__</span>. Corpora: 30 English Bible translations, a Project Gutenberg English sample (14 M letters), the 8 Latin-language books in the Gutenberg dump, the Lorem ipsum / Cicero <i>De finibus</i> 1.32–33 source text, and the InDesign filler sample.</p>
<h3>4 · The English caption</h3>
<p>“I loved my midnight photoshoot, there are so many great choices.” has 11 words and 52 letters; the bubble has 8 words and 42 signs. The caption has no Q, but the bubble has two hill signs, each followed by a quail chick. Even a vowel-less (Egyptian-style) spelling of the caption would need R, D, G and SH/CH signs, and none appears. The bubble is not an encoding of the caption.</p>
</section>

<section id="egyptian">
<h2>Not Egyptian either</h2>
<ul>
<li>The lasso (V4) is the two-consonant sign <i>wꜣ</i> in real Egyptian. Using it as a vowel O is a modern chart convention.</li>
<li>The lion stands for L only in Ptolemaic-era spellings of foreign names (Cleopatra, Ptolemy). Normal Egyptian has no L.</li>
<li>Real Egyptian words end in determinatives (picture classifiers) and are arranged in square groups. Here every word is a flat string of one-sound signs, one per letter, including vowels Egyptian never wrote.</li>
<li>The museum mummy’s name, Tash-pen-Khonsu, would need the pool sign (š) and the placenta sign (ḫ); neither appears.</li>
</ul>
</section>

<section id="tools">
<h2>Encoder / decoder</h2>
<div class="gallery">
<div class="panel">
<h3 style="margin-top:0">Encoder: text → hieroglyphs</h3>
<p class="small muted">Modern chart alphabet: A vulture, B foot, C/K basket, D hand, E/I reed, F/V viper, G jar stand, H shelter, J cobra, L lion, M owl, N water, O lasso, P stool, Q hill, R mouth, S folded cloth, T bread, U/W chick, X basket+cloth, Y double reed, Z bolt.</p>
<textarea id="encin" rows="3">I loved my midnight photoshoot</textarea>
<div class="controls"><label><input type="checkbox" id="digraph"> CH, SH, KH as single signs</label></div>
<div class="out"><div class="hg" id="encout"></div><div class="small" id="encnote"></div></div>
</div>
<div class="panel">
<h3 style="margin-top:0">Decoder: signs → letters</h3>
<div class="controls"><label>input: <select id="decmode" style="width:auto">
<option value="code">sign codes (RKSMAOWTLPQNH)</option><option value="bart">Bart’s letters</option><option value="uni">Unicode hieroglyphs</option></select></label></div>
<textarea id="decin" rows="3">RKRRS MAROS AWTATR OMOLWP TATRWM QWNT QWR KOMNRHL</textarea>
<div class="out" id="decout"></div>
<p class="small muted">Each word is checked against the InDesign filler vocabulary (__FTYPES__ words): <span class="tag ex">exact</span> <span class="tag ne">1 letter off / part of a word</span> <span class="tag none">no match</span></p>
</div>
</div>
</section>

<section id="source">
<h2>Source & files</h2>
<blockquote>OK so long story short in NZ it is school holidays and the city museum is running a mystery night ...the kids have to go around collecting clues to solve it. this was in the Egypt section. The symbol space doesn't fully match either of the substitution charts David W sent … either way no joy in the solvers. even the mummies name tash pen khonsu fails to mesh … It was the Canterbury museum. … The mummy was one of the suspects but was seen by other characters having her photo taken in the photographic shop in the early settlers street. … this is likely to be just random typings to look the part … i was just curious if someone had coded in something humorous.
<footer>Bart Wenmeckers, posting the photo (Canterbury Museum, Christchurch, New Zealand). The alphabet chart was sent by David W. No post URL was given.</footer></blockquote>
<ul class="small">
<li><code>img/speech-bubble.png</code>: the photo. <code>img/signs/*.png</code>: one crop of each sign. <code>img/bart-split-pairs.png</code>, <code>img/noto-v-series.png</code>: comparison figures.</li>
<li><code>work/glyph_boxes.py</code>: hand-checked boxes for all 42 signs (used by the visualizer). <code>work/render_noto.py</code>: font comparison sheet.</li>
<li><code>work/battery.py</code>, <code>work/streamscan.c</code>, <code>work/run_battery.sh</code>: the tests and their controls. Results are in <code>work/battery_results.json</code> and <code>work/stream_results.txt</code>.</li>
<li><code>work/extract_filler.py</code>: extracts the filler from the design-guide PDF. Output: <code>work/indesign_filler_sample.txt</code>, <code>work/indesign_filler_vocab.json</code>, <code>work/filler_stats.txt</code>. <code>work/latin_sources.txt</code>: Lorem ipsum + Cicero source passage.</li>
<li><code>fonts/noto-egyptian-subset.woff2</code>: 27-sign subset of Noto Sans Egyptian Hieroglyphs, © 2017 Google, SIL Open Font License 1.1 (see <code>fonts/NOTICE.txt</code>).</li>
<li><code>work/build_report.py</code> builds this page.</li>
</ul>
</section>
</main>
<script>
const GLYPHS = __GLYPHS__;
const SIGNS = __SIGNS__;
const VOCAB = __VOCAB__;
const BART2CODE = __BART2CODE__;
const $ = id => document.getElementById(id);
function val(c){
  if(c==='R') return $('reedval').value;
  if(c==='K') return $('basketval').value;
  if(c==='W') return $('chickval').value;
  return SIGNS[c].v;
}
// ---------- visualizer
const viz = $('vizbox'); const boxes = [];
GLYPHS.forEach((g,k)=>{
  const d = document.createElement('div'); d.className='gbox';
  d.style.left=g.x+'%'; d.style.top=g.y+'%'; d.style.width=g.ww+'%'; d.style.height=g.hh+'%';
  const lab=document.createElement('span'); lab.className='lab'; d.appendChild(lab);
  d.addEventListener('mouseenter',()=>tip(g)); d.addEventListener('click',()=>select(g.c));
  viz.appendChild(d); boxes.push([d,lab,g]);
});
function tip(g){
  const s=SIGNS[g.c];
  $('tip').innerHTML = `<span class="hg">${s.u}</span> <b>${s.g} ${s.n}</b>, word ${g.w+1}, sign ${g.i+1}. `+
    `Alphabet value <b>${s.a}</b>, Egyptian value <i>${s.e}</i>, David W chart <b>${s.d}</b>, Bart’s letter <code>${g.b}</code>. `+
    `This sign appears ${GLYPHS.filter(x=>x.c===g.c).length}× on the wall.`;
}
let selected=null;
function select(c){ selected = selected===c?null:c; boxes.forEach(([d,l,g])=>d.classList.toggle('sel',g.c===selected)); }
function relabel(){
  const mode=$('labmode').value;
  viz.classList.toggle('labels',$('showlab').checked);
  boxes.forEach(([d,l,g])=>{ l.textContent = mode==='read'?val(g.c): mode==='code'?g.c : mode==='bart'?g.b : SIGNS[g.c].e.split(' ')[0]; });
  const words=[]; GLYPHS.forEach(g=>{ (words[g.w]=words[g.w]||[]).push(val(g.c)); });
  $('vizreading').textContent = words.map(w=>w.join('')).join(' ');
}
['showlab','labmode','reedval','basketval','chickval'].forEach(id=>$(id).addEventListener('change',relabel));
relabel();
// ---------- encoder
const ENC = {A:'\u{1313F}',B:'\u{130C0}',C:'\u{133A1}',D:'\u{130A7}',E:'\u{131CB}',F:'\u{13191}',G:'\u{133BC}',H:'\u{13254}',I:'\u{131CB}',J:'\u{13193}',
  K:'\u{133A1}',L:'\u{130ED}',M:'\u{13153}',N:'\u{13216}',O:'\u{1336F}',P:'\u{132AA}',Q:'\u{1320E}',R:'\u{1308B}',S:'\u{132F4}',T:'\u{133CF}',U:'\u{13171}',
  V:'\u{13191}',W:'\u{13171}',X:'\u{133A1}\u{132F4}',Y:'\u{131CC}',Z:'\u{13283}'};
const DIG = {CH:'\u{1337F}',SH:'\u{13219}',KH:'\u{1340D}'};
const WALL = new Set('ACEHIKLMNOPQSTUW'.split(''));
function encode(){
  const t=$('encin').value.toUpperCase(); let out='', miss=new Set();
  for(let i=0;i<t.length;i++){
    const two=t.substr(i,2);
    if($('digraph').checked && DIG[two]){ out+=DIG[two]; miss.add(two); i++; continue; }
    const c=t[i];
    if(ENC[c]){ out+=ENC[c]; if(!WALL.has(c)) miss.add(c); }
    else if(/\s/.test(c)) out+=' ';
  }
  $('encout').textContent=out;
  $('encnote').innerHTML = miss.size? `Needs signs that are <b>not</b> on the wall: <span class="miss">${[...miss].join(' ')}</span>` : 'Uses only signs that appear on the wall.';
}
['encin','digraph'].forEach(id=>$(id).addEventListener('input',encode)); encode();
// ---------- decoder
const UNI2CODE={}; Object.entries(SIGNS).forEach(([c,s])=>UNI2CODE[s.u]=c);
const ALTS={R:['I','E'],K:['C','K'],W:['U','W']};
function ed1(a,b){ if(Math.abs(a.length-b.length)>1) return false;
  if(a.length===b.length){let d=0;for(let i=0;i<a.length;i++) if(a[i]!==b[i]) d++; return d===1;}
  if(a.length>b.length)[a,b]=[b,a]; for(let i=0;i<b.length;i++) if(b.slice(0,i)+b.slice(i+1)===a) return true; return false; }
function readings(code){ let rs=['']; for(const c of code){ const vs=ALTS[c]||[SIGNS[c]?SIGNS[c].v:'?']; const n=[]; rs.forEach(r=>vs.forEach(v=>n.push(r+v))); rs=n; if(rs.length>512) break; } return rs; }
const VW=Object.keys(VOCAB);
function look(code){
  const rs=readings(code).map(r=>r.toLowerCase());   // default reading (I, C, U) first
  for(const r of rs) if(VOCAB[r]) return {r, cls:'ex', why:`exact: ${r} ×${VOCAB[r]}`};
  // one-letter neighbours, preferring a missing letter (insertion) over a changed or extra letter
  const r0=rs[0]; const nb=[];
  for(const r of rs) for(const w of VW){
    if(!ed1(r,w)) continue;
    const kind = w.length>r.length?3 : w.length===r.length?2 : 1;
    nb.push({r,w,score:kind*1e6+(r===r0?5e5:0)+VOCAB[w]});
  }
  if(nb.length){ nb.sort((a,b)=>b.score-a.score); const seen=new Set(); const top=nb.filter(x=>!seen.has(x.w)&&seen.add(x.w)).slice(0,2);
    return {r:top[0].r, cls:'ne', why:'≈ '+top.map(x=>`${x.w} ×${VOCAB[x.w]}`).join(', ')}; }
  if(r0.length>=4){ let best=null;
    for(const r of rs) for(const w of VW) if(w.includes(r) && (!best||VOCAB[w]>VOCAB[best.w])) best={r,w};
    if(best) return {r:best.r, cls:'ne', why:`part of ${best.w} ×${VOCAB[best.w]}`}; }
  return {r:r0, cls:'none', why:'no match'};
}
function decode(){
  const mode=$('decmode').value; let words;
  const raw=$('decin').value.trim();
  if(mode==='uni') words=raw.split(/\s+/).map(w=>[...w].map(ch=>UNI2CODE[ch]||'').join('')).filter(Boolean);
  else if(mode==='bart') words=raw.toUpperCase().split(/[^A-Z]+/).filter(Boolean).map(w=>[...w].map(ch=>BART2CODE[ch]||'?').join(''));
  else words=raw.toUpperCase().split(/[^A-Z]+/).filter(Boolean);
  const parts=words.map(w=>{ const L=look(w); const sig=[...w].map(c=>SIGNS[c]?SIGNS[c].u:'?').join('');
    return `<div><span class="hg">${sig}</span> <code>${w}</code> → <b class="mono">${L.r.toUpperCase()}</b><span class="tag ${L.cls}">${L.why}</span></div>`; });
  $('decout').innerHTML = parts.join('') || '<span class="muted">Nothing to decode.</span>';
}
$('decmode').addEventListener('change',()=>{ const m=$('decmode').value;
  $('decin').value = m==='bart' ? 'ABCCD EFCGH FIJFJC GEGKIL JFJCIE MINJ MIC OGENCPK' : m==='uni' ? '__UNIWALL__' : 'RKRRS MAROS AWTATR OMOLWP TATRWM QWNT QWR KOMNRHL'; decode(); });
$('decin').addEventListener('input',decode); decode();
</script>
</body>
</html>
'''

signs_js = {c: {'g': s[0], 'u': chr(s[1]), 'n': s[2], 'a': s[3], 'd': s[4], 'e': s[5], 'v': DEFAULT[c]} for c, s in SIGNS.items()}
bart2code = {}
for cw, bw in zip(codes, BART):
    for c, b in zip(cw, bw):
        bart2code[b] = c
uniwall = ' '.join(''.join(chr(SIGNS[c][1]) for c in w) for w in codes)

rep = {
    '__READING__': reading,
    '__SIGNROWS__': '\n'.join(sign_rows),
    '__LINEROWS__': '\n'.join(line_rows),
    '__FROWS__': frows,
    '__FTOK__': fmt(fstats['tokens']), '__FTYPES__': fmt(fstats['types']), '__FHAPAX__': fmt(fstats['hapax']),
    '__PMISS__': f"{100*fstats['share_rdbfgvxjyz']:.1f}", '__PNONE__': f"{fstats['P_none_in_42']:.3f}",
    '__CSP__': csp_rows, '__SCAN__': scan_rows, '__STREAM__': ''.join(srows),
    '__CTLTEXT__': esc(R['csp_control']['plaintext']), '__CTLN__': str(R['csp_control']['solutions']),
    '__CTLOK__': 'yes' if R['csp_control']['true_key_found'] else 'NO',
    '__SCTLOK__': 'yes' if R['scan_control']['found'] else 'NO',
    '__STREAMCTL__': 'yes' if ctl_ok else 'NO',
    '__GLYPHS__': json.dumps(glyphs_js, separators=(',', ':')),
    '__SIGNS__': json.dumps(signs_js, ensure_ascii=False, separators=(',', ':')),
    '__VOCAB__': json.dumps(vocab, separators=(',', ':')),
    '__BART2CODE__': json.dumps(bart2code),
    '__UNIWALL__': uniwall,
}
for k, v in rep.items():
    page = page.replace(k, v)
left = re.findall(r'__[A-Z]+__', page)
assert not left, left
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html', len(page), 'bytes; reading:', reading)
