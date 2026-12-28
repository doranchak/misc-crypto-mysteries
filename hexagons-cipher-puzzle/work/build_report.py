# Build hexagons-cipher-puzzle/index.html  (run from the folder root:  python3 work/build_report.py)
import json, html, sys, itertools
from collections import Counter
sys.path.insert(0, 'work')
import decode as D

cells = json.load(open('results/cells.json'))
col = D.col
path = D.path
runs = D.runs
KEY = D.KEY
PLAIN = D.pt
assert PLAIN == 'ENDLESSSTREAMSOFHEXAGONSANDOTHERFUNMATERIALS'
WORDS = 'ENDLESS STREAMS OF HEXAGONS AND OTHER FUN MATERIALS'

# ---- per-run bookkeeping
ring_of = {}
for k in range(10):
    for j, c in enumerate(D.ring(k)):
        ring_of[c] = (k, j)
run_rows = []
i = 0
for n_run, (c, n) in enumerate(runs):
    idx = list(range(i, i + n))
    rings = sorted(set(ring_of[path[t]][0] for t in idx))
    run_rows.append(dict(n=n_run + 1, color=c, length=n, start=i, end=i + n - 1, rings=rings, letter=KEY[n]))
    i += n
assert i == 271

esc = html.escape

# ---- tables
def runs_table():
    out = ['<table><tr><th>#</th><th>letter</th><th>colour</th><th>run length</th><th>path cells</th><th>ring(s)</th></tr>']
    for r in run_rows:
        cname = 'green' if r['color'] == 'G' else 'black'
        sw = f'<span class="sw {r["color"]}"></span>'
        rr = ', '.join(map(str, r['rings']))
        out.append(f'<tr data-run="{r["n"]-1}"><td>{r["n"]}</td><td class="L">{r["letter"]}</td><td>{sw} {cname}</td>'
                   f'<td class="num">{r["length"]}</td><td class="mono">{r["start"]}–{r["end"]}</td><td>{rr}</td></tr>')
    out.append('</table>')
    return '\n'.join(out)

def ring_table():
    out = ['<table><tr><th>ring k</th><th>cells (6k)</th><th>colours, clockwise from the cell k steps west of the centre</th><th>letters that use this ring</th></tr>']
    for k in range(10):
        rg = D.ring(k)
        s = ''.join(col[c] for c in rg)
        lets = ''.join(r['letter'] for r in run_rows if k in r['rings'])
        cs = ''.join(f'<i class="{ch}">{ch}</i>' for ch in s)
        out.append(f'<tr><td class="num">{k}</td><td class="num">{len(rg)}</td><td class="rs">{cs}</td><td class="mono">{lets}</td></tr>')
    out.append('</table>')
    return '\n'.join(out)

def grid_text():
    rows = sorted(set(c['r'] for c in cells))
    lines = []
    for r in rows:
        rc = sorted([c for c in cells if c['r'] == r], key=lambda c: c['h'])
        pad = ' ' if rc[0]['h'] % 2 else ''
        s = ' '.join(('G' if c['c'] == 'G' else 'B') if c['vis'] >= 0.99 else ('g' if c['c'] == 'G' else 'b') for c in rc)
        lines.append(f'row {r:>3}  {pad}{s}')
    return '\n'.join(lines)

freq = Counter(PLAIN)
inv = {v: k for k, v in KEY.items()}
def key_tables():
    a = ['<table><tr><th>run length</th><th>letter</th><th>× in message</th><th>cells used</th></tr>']
    for n in range(1, 27):
        if n in KEY:
            L = KEY[n]
            a.append(f'<tr><td class="num">{n}</td><td class="L">{L}</td><td class="num">{freq[L]}</td><td class="num">{freq[L]*n}</td></tr>')
        else:
            a.append(f'<tr><td class="num">{n}</td><td class="na">—</td><td class="na">0</td><td class="na">0</td></tr>')
    a.append(f'<tr><th colspan="3">total</th><th class="num">{sum(freq[KEY[n]]*n for n in KEY)}</th></tr></table>')
    b = ['<table><tr><th>letter</th><th>run length</th><th>× in message</th></tr>']
    for L in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        if L in inv:
            b.append(f'<tr><td class="L">{L}</td><td class="num">{inv[L]}</td><td class="num">{freq[L]}</td></tr>')
        else:
            b.append(f'<tr><td class="L dim">{L}</td><td class="na">—</td><td class="na">0</td></tr>')
    b.append('</table>')
    return '\n'.join(a), '\n'.join(b)
keyA, keyB = key_tables()

# ---- JS data
jcells = [[c['r'], c['h'], c['cx'], c['cy'], c['vis'], c['c']] for c in cells]
jpath = [list(p) for p in path]
jruns = [[c, n] for c, n in runs]
pathstr = ''.join(col[c] for c in path)

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hexagons – Cipher puzzle (u/anon00f): colour runs on concentric hexagonal rings</title>
<style>
:root{--bg:#f6f9f4;--panel:#fff;--ink:#1d2a1b;--muted:#5d6a58;--line:#dce5d4;--soft:#edf3e7;
  --accent:#2f6b14;--blue:#1f5fa8;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1180px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:14px}
h2{font-size:21px;margin:0 0 8px}
h3{font-size:16px;margin:18px 0 6px}
section{margin-top:40px}
a{color:var(--blue)}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code,.mono{font-family:var(--mono);font-size:13px}
code{background:var(--soft);padding:1px 5px;border-radius:4px}
.answer{background:#fff;border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:14px 20px;margin-top:16px}
.answer .pt{font:600 23px/1.45 Georgia,"Times New Roman",serif;color:#1c2b12}
.answer .raw{font-family:var(--mono);font-size:14px;color:var(--muted);word-break:break-all;margin-top:6px}
nav.toc{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin-top:22px}
nav.toc ol{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}
@media (max-width:700px){nav.toc ol{columns:1}}
.twocol{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}
@media (max-width:860px){.twocol{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}
figure{margin:0} figure img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:6px;display:block}
figcaption{font-size:13px;color:var(--muted);margin-top:4px}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);font-size:14px}
th,td{padding:3px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
td.L{font:700 17px var(--mono);color:var(--accent);text-align:center}
td.L.dim{color:#b7c2b0}
td.na{color:#aab3a4;text-align:center}
td.num,th.num{text-align:right;font-family:var(--mono)}
td.rs{font:12px var(--mono);letter-spacing:0;word-break:break-all;max-width:560px}
td.rs i{font-style:normal;display:inline-block;width:9px;text-align:center}
td.rs i.G{background:#1fc20e;color:#063;} td.rs i.B{background:#111;color:#9c9}
.sw{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:-1px;border:1px solid #888}
.sw.G{background:#20c20e}.sw.B{background:#000}
tr.hl td{background:#fff3c4}
.scroll{max-height:560px;overflow:auto;display:inline-block}
.vizbox{position:relative;max-width:760px}
.vizbox svg{width:100%;height:auto;display:block;background:#000;border-radius:6px}
#tip{position:absolute;pointer-events:none;background:rgba(20,30,20,.94);color:#fff;font:13px var(--mono);padding:5px 8px;border-radius:5px;display:none;white-space:nowrap;z-index:3}
.ctl{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:8px 0}
.ctl label{font-size:14px}
textarea,input[type=text]{width:100%;font:14px var(--mono);border:1px solid var(--line);border-radius:6px;padding:6px 8px;background:#fff}
button,select{font:13px -apple-system,Segoe UI,sans-serif;border:1px solid #a9bd9a;background:#f0f6ea;border-radius:5px;padding:4px 10px;cursor:pointer}
button.on{background:#2f6b14;color:#fff;border-color:#2f6b14}
.out{font:14px var(--mono);background:var(--soft);border-radius:6px;padding:8px 10px;word-break:break-all;min-height:2em}
.strip{display:flex;flex-wrap:wrap;gap:3px;margin:6px 0}
.strip span{font:700 17px var(--mono);border:1px solid var(--line);background:#fff;border-radius:4px;padding:1px 5px;cursor:pointer;color:var(--accent);min-width:22px;text-align:center}
.strip span.gap{border:none;background:none;cursor:default;min-width:8px}
.strip span.sel{background:#ffe9a8;border-color:#c99a00}
.strip span.pending{color:#c5cfbf}
pre.grid{font:12.5px/1.35 var(--mono);background:#fff;border:1px solid var(--line);border-radius:6px;padding:8px 10px;overflow:auto}
.hints td:first-child{white-space:nowrap;font-family:var(--mono);font-size:12.5px}
#encsvg{width:100%;max-width:520px;height:auto;background:#000;border-radius:6px;display:block}
</style>
</head>
<body>
<header>
<h1>“Hexagons – Cipher puzzle”: colour runs on concentric hexagonal rings</h1>
<div class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/1ihntva/hexagons_cipher_puzzle/">1ihntva</a> by u/anon00f, 4 February 2025 (flair: Unsolved). Report written 26 December 2026.</div>
<div class="status">SOLVED here. All 44 runs decode under one simple substitution to a 44-letter sentence that starts with “Endless”, as the creator’s hints said.</div>
<div class="answer">
  <div class="pt">“Endless streams of hexagons and other fun materials”</div>
  <div class="raw">ENDLESSSTREAMSOFHEXAGONSANDOTHERFUNMATERIALS (44 letters)</div>
</div>
<p><b>Method.</b> Start at the hexagon in the exact centre of the picture. Read it, then each hexagonal ring around it in turn, out to ring 9. Read each ring clockwise, starting at the cell <i>k</i> steps due west (left) of the centre. Count how many cells in a row share a colour, and let a run carry on from the end of one ring into the start of the next. Rings 0–9 hold 1 + 6 + 12 + … + 54 = <b>271 cells</b>, and they split into exactly <b>44 runs</b>. Each run length stands for one letter (a simple substitution, not A=1…Z=26):</p>
<p class="mono" style="font-size:15px">1=E 2=S 3=O 4=R 5=T 6=N 7=A 8=D 9=L 10=M 11=F 12=H 13=X 14=G 15=U 16=I</p>
<p>For example, the green centre cell is a run of 1 (<b>E</b>), and the whole first ring, six black cells, is a run of 6 (<b>N</b>). The cells outside ring 9 (the corners and edges of the frame) are not read.</p>
<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#orig">Original image and the thread’s hints</a></li>
<li><a href="#viz">Visualizer: hover, click, play the reading order</a></li>
<li><a href="#trans">Transcription (grid, rings, 44 runs)</a></li>
<li><a href="#key">Full key table</a></li>
<li><a href="#encdec">Encoder / decoder</a></li>
<li><a href="#how">How it was found</a></li>
<li><a href="#trailer">The extra data after the PNG’s end</a></li>
<li><a href="#credits">Sources &amp; credits</a></li>
<li><a href="#open">Open questions</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>
</header>
<main>

<section id="orig">
<h2>1. Original image and the thread’s hints</h2>
<div class="twocol">
<figure><img src="img/c893mesju5he1.png" alt="Hexagons puzzle: green and black hexagons with white borders between colours">
<figcaption>The puzzle, <a href="https://i.redd.it/c893mesju5he1.png">i.redd.it/c893mesju5he1.png</a> (1000 × 1000 PNG). Pointy-top hexagons, 48.5 px apart, rows 42 px apart. The frame shows 23 rows of 20 cells (460 cells). The top and bottom rows are only 57 % visible, and the side cells are cut off. The centre of the picture is exactly the centre of one green hexagon, and that hexagon is completely surrounded by black.</figcaption></figure>
<div>
<p>The post has only the image. Everything else the creator said is in the comments (copied from the saved page; the Arctic Shift comments API answered “Technical difficulties”):</p>
<table class="hints">
<tr><th>when (UTC)</th><th>who</th><th>comment</th></tr>
<tr><td>02-04 19:39</td><td>u/YefimShifrin</td><td>Does the difference in line thickness play some role? — <b>OP: “Nope”</b></td></tr>
<tr><td>02-04 21:19</td><td>u/Adventurous_Fill7251</td><td>A binary string, left-right-top-to-bottom or in circles? Is that the full picture? It seems cropped.</td></tr>
<tr><td>02-05 02:37</td><td>u/Zestyclose-Code-2737</td><td>Since it’s Hexagons, does it involve hexadecimal, or base 6? — <b>OP: “None of those”</b></td></tr>
<tr><td>02-05 02:59</td><td>u/Serpentarrius</td><td>Does anyone else see zygarde?</td></tr>
<tr><td>02-05 05:24</td><td><b>u/anon00f</b></td><td><b>Hint: 44 letters long</b></td></tr>
<tr><td>02-05 14:27</td><td>u/majneki</td><td>Counted consecutive colours in the first rows, full hexagons only: “1 2 1 5 6 2 1 1 2 1 2 5 1 4 …” — <b>OP: “Getting close”</b></td></tr>
<tr><td>02-06 06:08</td><td>u/codewarrior0</td><td>“Looks like runs of consecutive colors read in a spiral or concentric hexagons, probably outward. Didn’t find the right reading frame after three attempts.”</td></tr>
<tr><td>02-06 14:15</td><td>u/majneki</td><td>“There probably has to be a reason for those large connected green areas.”</td></tr>
<tr><td>02-06 16:42</td><td>u/DragonFibre</td><td>About 20 × 22 = 440 hexes, 10 per character; maybe barcode characters? Looks like a dog’s face.</td></tr>
<tr><td>02-06 23:16</td><td><b>u/anon00f</b></td><td><b>Hint: First word is endless</b></td></tr>
</table>
<p class="small muted">Every hint fits the solution. The message is runs of consecutive colours (“Getting close”), read on concentric hexagons from the centre outwards, which was u/codewarrior0’s idea. It has 44 letters, and the first word is ENDLESS. Line thickness, hexadecimal and base 6 play no part. Nobody in the thread found the reading frame or the letter key.</p>
</div></div>
</section>

<section id="viz">
<h2>2. Visualizer</h2>
<p>Hover over a cell to see its ring, its place in the ring, and the run and letter it belongs to. Click a letter in the strip, or a row of the run table, to highlight that run. <b>Play</b> walks the reading path one cell at a time. <b>Edit cells</b> lets you click cells to flip their colour; the decoder in §5 reads the edited picture.</p>
<div class="ctl">
 <button id="bPlay">▶ Play</button><button id="bReset">reset</button>
 <label>speed <input id="speed" type="range" min="1" max="60" value="18"></label>
 <label><input type="checkbox" id="cLetters" checked> letters on runs</label>
 <label><input type="checkbox" id="cPath"> reading path</label>
 <label><input type="checkbox" id="cRings"> ring numbers</label>
 <label><input type="checkbox" id="cDim" checked> dim cells outside ring 9</label>
 <button id="bEdit">Edit cells</button><button id="bRestore">restore original</button>
</div>
<div class="strip" id="strip"></div>
<div class="twocol">
<div class="vizbox" id="vizbox"><svg id="vizsvg" viewBox="30 30 940 940"></svg><div id="tip"></div></div>
<div><div class="scroll">__RUNS_TABLE__</div></div>
</div>
</section>

<section id="trans">
<h2>3. Transcription</h2>
<h3>3a. The whole frame (23 rows × 20 cells)</h3>
<p class="small muted">G = green, B = black. Lower case marks cells that the frame cuts off (less than 99 % visible). Odd rows are shifted half a cell to the right. Columns are cells, not pixels.</p>
<pre class="grid">__GRID__</pre>
<p class="small muted">How it was read: the hexagon lattice was fitted to 248 complete hexagons (centres <code>x = 64.92 + 24.252·h</code>, <code>y = 79.51 + 42.000·r</code>, h + r even; largest error 0.9 px). Each cell’s colour is the majority of the pixels inside 85 % of its outline, leaving out the drawn lines. The PNG has only three colours plus the frame’s anti-aliasing, so no cell is in doubt. The only two mixed samples are slivers that the frame cuts off at the left edge, and they are outside the message.</p>
<h3>3b. The ten rings that carry the message</h3>
<p class="small muted">The centre cell is row 10, h = 18 (pixel 501.5, 499.5). Ring k starts k cells due west of it. It runs k cells up-right, then k right, k down-right, k down-left, k left and k up-left, back next to the start.</p>
<div class="scroll" style="max-height:none">__RING_TABLE__</div>
<h3>3c. The 44 runs</h3>
<p class="mono">__RUNSEQ__</p>
<p class="mono">__VALSEQ__</p>
</section>

<section id="key">
<h2>4. Full key table</h2>
<p>Each letter is one run of same-coloured cells along the reading path. The colours simply take turns (green, black, green …, starting with green in the centre), so colour carries no information. Only the length does. The message uses 16 different letters, with run lengths 1–16. Lengths 17–26 and the ten letters B C J K P Q V W Y Z never occur, so the picture does not say what they would be.</p>
<div class="twocol">
<div><h3>Run length → letter</h3>__KEYA__</div>
<div><h3>Letter → run length (all 26 letters)</h3>__KEYB__</div>
</div>
<p class="note">The key is not A=1…Z=26. It roughly follows letter frequency in this very sentence: E and S, the two commonest letters (6× each), get lengths 1 and 2, and the letters used once (X G U I) get 13–16. The lengths add up to exactly 271, the size of a complete hexagon of radius 9 (1 + 3·9·10). Sorting strictly by frequency, the cheapest possible key, would use only 261 cells. So the creator probably adjusted the middle of the order (O R T N A = 3–7) to fill the hexagon exactly. That last point is our inference.</p>
</section>

<section id="encdec">
<h2>5. Encoder / decoder</h2>
<div class="twocol">
<div class="card">
<h3>Encoder</h3>
<p class="small">Letters are turned into run lengths with the key below and laid out on the rings, starting with green in the centre. Unused cells in the last ring are shown grey. Lengths 17–26 (B C J K P Q V W Y Z) are <i>our</i> extension so that every letter can be encoded. The puzzle never uses them.</p>
<label class="small">Key (letter for length 1, 2, 3, …)</label>
<input type="text" id="keyIn" value="ESORTNADLMFHXGUIBCJKPQVWYZ">
<label class="small">Plaintext</label>
<textarea id="encIn" rows="2">Endless streams of hexagons and other fun materials</textarea>
<div class="ctl"><button id="bEnc">encode</button><span id="encStat" class="small muted"></span></div>
<svg id="encsvg" viewBox="0 0 520 520"></svg>
</div>
<div class="card">
<h3>Decoder</h3>
<p class="small">Input: the colours along the reading path (G/B, in the order of §3b), or a list of run lengths separated by spaces. The box starts with the puzzle’s 271 path cells. If you change cells in the visualizer’s edit mode, the box updates.</p>
<textarea id="decIn" rows="6">__PATHSTR__</textarea>
<div class="ctl"><button id="bDec">decode</button><button id="bDecPuzzle">load puzzle</button></div>
<div class="small muted">runs</div><div class="out" id="decRuns"></div>
<div class="small muted">text</div><div class="out" id="decOut"></div>
</div>
</div>
</section>

<section id="how">
<h2>6. How it was found</h2>
<ol>
<li><b>Grid.</b> We fitted the lattice and read every cell (§3a). A self-translation search found no repeating tile, unlike the creator’s later puzzles <a href="../ice-cipher-puzzle/index.html">Ice</a> and Shine. Nothing else is hidden in the pixels: there is no shading, and line thickness carries nothing, as the OP said.</li>
<li><b>Straight readings fail.</b> Read in a straight line, the runs average only 2.5–3 cells in all three hexagon directions. Rows, columns, boustrophedon, the diagonals, rectangular and Ulam spirals and an Archimedean spiral all give 104–183 runs, far more than 44 letters. We also tried run length = A1Z26, run pairs as Polybius or T9 codes, Morse with runs as dots and dashes, and 5-bit, 6-bit (Base64), 7-bit and 8-bit binary along every one of those paths. None of them gives ENDLESS anywhere. Neither do 7-cell “flower” glyphs (all bits are about 50 % green, and 33–41 different patterns appear among about 54 flowers, which looks random) or 10-cell blocks.</li>
<li><b>The centre is special.</b> The middle of the picture is the middle of an isolated green cell, and its whole first ring is black, a ring with no colour change. Counting colour changes around each ring k = 2…9 of that cell gives 2+6+6+4+4+8+6+8 = <b>44</b>. Every other possible centre gives 50–62. So the picture is built of concentric rings around this cell, as u/codewarrior0 guessed.</li>
<li><b>Finding the reading frame.</b> We walked the rings in turn (each of the 6 possible start corners, both directions, start shifted by 0, ±1 or ±k cells) and let runs carry on from ring to ring. The 36 different frames give 44–51 runs for rings 0–9. Next, we dropped A1Z26 and looked only at the <i>pattern</i> ENDLESS = x₀ x₁ x₂ x₃ x₀ x₄ x₄. Four frames show that pattern at the start, and only one of them has exactly 44 runs (it is also the frame with the fewest runs): each ring starts due west of the centre and is read clockwise (<code>work/frame_uniqueness.py</code>). It begins <code>1 6 8 9 1 2 2</code>, so E=1, N=6, D=8, L=9, S=2.</li>
<li><b>Reading it off.</b> The next runs are <code>2 5 4 1 7 10 2</code>, the shape S?? E ?? S, which gives STREAMS. Then <code>3 11 12 1 13 7 14 3 6 2</code> gives OF HEXAGONS (the O repeats as 3), <code>7 6 8</code> AND, <code>3 5 12 1 4</code> OTHER, <code>11 15 6</code> FUN and <code>10 7 5 1 4 16 7 9 2</code> MATERIALS. In MATERIALS, L comes out as 9 again, as it did in ENDLESS. All 44 runs fit one length → letter table with no clash, and the 44 letters are exactly the 44 the OP announced.</li>
</ol>
<p class="small muted">Why counting along rows looked “close”: the counting was right, but the path was wrong, and so was the assumption that the length is the letter’s place in the alphabet.</p>
</section>

<section id="trailer">
<h2>7. The extra data after the PNG’s end</h2>
<div class="twocol">
<div>
<p>The PNG served by Reddit is 81,638 bytes, but the image itself ends at byte 34,705, where the <code>IEND</code> chunk is. After it come 46,933 more bytes: the tail of an <i>earlier</i> PNG (8 KB <code>IDAT</code> chunks, then its own <code>IEND</code>). This is what happens when a file is saved over without being shortened, the same bug as “aCropalypse”. We put the pieces of the zlib stream back together, found where a deflate block starts by trying every bit offset (bit 21,784), and inflated it with an unknown 32 KB history window. The result is the last 545 rows of a 1000-px-wide RGBA image (4,001-byte scanlines, all filtered with “Sub”).</p>
<p>Without the history, any unknown byte spoils the rest of its row, but the left edges that survive already show the same frame and hexagons. Filling the missing window with the current picture’s own data makes every row decode, and <b>all 545 rows match the current picture pixel for pixel</b> (0 differences). So the extra data is an older save of the same picture, not a hidden message (<a href="results/png_trailer.json">png_trailer.json</a>).</p>
</div>
<figure><img src="img/png-trailer-recovery-raw.png" alt="Recovered rows of the earlier PNG; magenta marks bytes that cannot be recovered"><figcaption>The recovered tail, before the missing window was filled in. Magenta marks bytes that depend on the missing 32 KB window.</figcaption></figure>
</div>
</section>

<section id="credits">
<h2>8. Sources &amp; credits</h2>
<ul>
<li>Puzzle: “Hexagons – Cipher puzzle”, r/codes, u/anon00f, 2025-02-04 — <a href="https://www.reddit.com/r/codes/comments/1ihntva/hexagons_cipher_puzzle/">reddit.com/r/codes/comments/1ihntva</a>; image <a href="https://i.redd.it/c893mesju5he1.png">i.redd.it/c893mesju5he1.png</a>. Hints by the creator u/anon00f (“44 letters long”, “Getting close”, “First word is endless”, “Nope”, “None of those”).</li>
<li>Thread contributors: u/majneki (run counting, the idea the creator called “getting close”), u/codewarrior0 (runs read on a spiral or on concentric hexagons, outwards: the right structure), u/DragonFibre, u/Adventurous_Fill7251, u/YefimShifrin, u/Zestyclose-Code-2737, u/Serpentarrius. The post was still flaired Unsolved when the page was saved.</li>
<li>Decryption (reading frame and key): this report, 2026-12-26.</li>
<li>Same creator, also in this collection: <a href="../ice-cipher-puzzle/index.html">Ice – Cipher puzzle</a> (snowflake glyphs, Base64 index) and <a href="../games-carcassonne-tile-cipher/index.html">Games – Cipher puzzle</a> (Carcassonne tile edges).</li>
<li>A web search for the exact sentence found no earlier source. It may be the creator’s own sentence.</li>
</ul>
</section>

<section id="open">
<h2>9. Open questions</h2>
<ul>
<li>How the key was chosen. It is close to frequency order, and its total (271) exactly fills a radius-9 hexagon. Whether the creator tuned it for that is a guess.</li>
<li>The 189 cells outside ring 9 (the corners and the cells cut by the frame) look like filler. They contain no second message that we could find.</li>
</ul>
</section>

<section id="files">
<h2>10. Files</h2>
<ul class="small">
<li><code>img/c893mesju5he1.png</code>: the puzzle; <code>img/png-trailer-recovery-raw.png</code>: the recovered tail of the earlier save.</li>
<li><code>work/extract.py</code>, <code>work/grid.py</code>: lattice fit and cell colours → <code>results/cells.json</code>, <code>results/components.json</code>.</li>
<li><code>work/decode.py</code>: the decoder (rings 0–9, west start, clockwise, runs → key) → <code>results/decode.json</code>.</li>
<li><code>work/ringruns_null.py</code>: colour changes per ring for every possible centre (44 only for the picture’s centre); <code>work/frame_uniqueness.py</code>, <code>work/spiral_iso.py</code>, <code>work/spiral_search3.py</code>: reading-frame and ENDLESS-pattern search.</li>
<li>Negative tests: <code>order_search.py</code>, <code>count_runs.py</code>, <code>spiral_search*.py</code>, <code>rings_sep.py</code>, <code>ulam.py</code>, <code>archimedes.py</code>, <code>zigzag_bands.py</code>, <code>bit_search*.py</code>, <code>bacon24.py</code>, <code>digit_search.py</code>, <code>freqorder_search.py</code>, <code>morse_search.py</code>, <code>morse2.py</code>, <code>flowers.py</code>, <code>flower_classes.py</code>, <code>periodicity.py</code>, <code>rotsym.py</code>, <code>symrep.py</code>, <code>ring6.py</code>, <code>pattern_search.py</code>.</li>
<li>PNG trailer: <code>work/acrop_inflate.py</code> (bit-offset search + tolerant inflate), <code>work/acrop_window.py</code> (re-inflate with a guessed window), <code>work/acrop_render.py</code> (unfilter and render) → <code>results/png_trailer.json</code>.</li>
<li><code>work/build_report.py</code>: builds this page.</li>
</ul>
</section>
<p class="small muted" style="margin:40px 0 30px">Report generated by work/build_report.py.</p>
</main>

<script>
const CELLS=__JCELLS__;
const PATH=__JPATH__;
const RUNS=__JRUNS__;
const KEY=__JKEY__;
const WORDS="__WORDS__";
const HX=24.252, DY=42.0, RAD=28.0, X0=64.92212779, Y0=79.50992281;
const GREEN="#20c20e";
const svgNS="http://www.w3.org/2000/svg";
function hexPts(cx,cy,R){let p=[];for(let i=0;i<6;i++){const a=Math.PI/180*(60*i+30);p.push((cx+R*Math.cos(a)).toFixed(1)+","+(cy+R*Math.sin(a)).toFixed(1));}return p.join(" ");}
const K=(r,h)=>r+","+h;
// path bookkeeping
const pathIdx={}; PATH.forEach((p,i)=>pathIdx[K(p[0],p[1])]=i);
const runOf=[]; {let i=0; RUNS.forEach((rn,j)=>{for(let t=0;t<rn[1];t++) runOf[i++]=j;});}
const ringOf=[]; {let i=0; for(let k=0;k<10;k++){const n=k?6*k:1; for(let j=0;j<n;j++) ringOf[i++]=[k,j,n];}}
const orig={}; CELLS.forEach(c=>orig[K(c[0],c[1])]=c[5]);
let cur=Object.assign({},orig);
// ---------- visualizer
const svg=document.getElementById("vizsvg"), tip=document.getElementById('tip'), box=document.getElementById('vizbox');
const defs=document.createElementNS(svgNS,'defs');
{const cp=document.createElementNS(svgNS,'clipPath');cp.setAttribute('id','frame');const rc=document.createElementNS(svgNS,'rect');
 rc.setAttribute('x',35);rc.setAttribute('y',35);rc.setAttribute('width',927);rc.setAttribute('height',930);cp.appendChild(rc);defs.appendChild(cp);}
svg.appendChild(defs);
const gCells=document.createElementNS(svgNS,'g'); gCells.setAttribute('clip-path','url(#frame)'); svg.appendChild(gCells);
const gPath=document.createElementNS(svgNS,'g'); svg.appendChild(gPath);
const gLab=document.createElementNS(svgNS,'g'); gLab.setAttribute('pointer-events','none'); svg.appendChild(gLab);
const frame=document.createElementNS(svgNS,'rect');
frame.setAttribute('x',33);frame.setAttribute('y',33);frame.setAttribute('width',931);frame.setAttribute('height',934);frame.setAttribute('rx',6);
frame.setAttribute('fill','none');frame.setAttribute('stroke','#fff');frame.setAttribute('stroke-width',4);frame.setAttribute('pointer-events','none');svg.appendChild(frame);
const poly={};
CELLS.forEach(c=>{const p=document.createElementNS(svgNS,'polygon');p.setAttribute('points',hexPts(c[2],c[3],RAD));
  p.dataset.k=K(c[0],c[1]);gCells.appendChild(p);poly[K(c[0],c[1])]=p;});
let playPos=null, editMode=false, selRun=null;
function paint(){
  const dim=document.getElementById('cDim').checked;
  CELLS.forEach(c=>{const k=K(c[0],c[1]),p=poly[k],i=pathIdx[k];let fill=cur[k]=='G'?GREEN:'#000';
    let op=1; if(i===undefined&&dim) op=0.28;
    if(playPos!==null&&i!==undefined&&i>playPos){fill='#3a3f38';}
    p.setAttribute('fill',fill);p.setAttribute('fill-opacity',op);
    let stroke=cur[k]=='G'?'#000':GREEN, sw=1;
    if(selRun!==null&&i!==undefined&&runOf[i]===selRun){stroke='#ffd23f';sw=4;}
    p.setAttribute('stroke',stroke);p.setAttribute('stroke-width',sw);});
  // boundaries in white: draw edges between differing neighbours
  drawLabels();
}
function curRuns(){const s=PATH.map(p=>cur[K(p[0],p[1])]);const out=[];let prev=null;s.forEach(x=>{if(x===prev)out[out.length-1][1]++;else{out.push([x,1]);prev=x;}});return out;}
function drawLabels(){
  gLab.innerHTML='';gPath.innerHTML='';
  if(document.getElementById('cPath').checked){
    const pl=document.createElementNS(svgNS,'polyline');
    pl.setAttribute('points',PATH.map(p=>(X0+HX*p[1]).toFixed(1)+','+(Y0+DY*p[0]).toFixed(1)).join(' '));
    pl.setAttribute('fill','none');pl.setAttribute('stroke','#ff4d4d');pl.setAttribute('stroke-width',2);pl.setAttribute('opacity',.8);pl.setAttribute('pointer-events','none');
    gPath.appendChild(pl);
    for(let k=1;k<10;k++){const i0=1+3*k*(k-1);const p=PATH[i0];const c=document.createElementNS(svgNS,'circle');
      c.setAttribute('cx',X0+HX*p[1]);c.setAttribute('cy',Y0+DY*p[0]);c.setAttribute('r',6);c.setAttribute('fill','#ff4d4d');c.setAttribute('pointer-events','none');gPath.appendChild(c);}
  }
  if(document.getElementById('cRings').checked){
    PATH.forEach((p,i)=>{const t=document.createElementNS(svgNS,'text');t.setAttribute('x',X0+HX*p[1]);t.setAttribute('y',Y0+DY*p[0]+5);
      t.setAttribute('text-anchor','middle');t.setAttribute('font-size','14');t.setAttribute('font-family','monospace');
      t.setAttribute('fill',cur[K(p[0],p[1])]=='G'?'#063':'#9c9');t.textContent=ringOf[i][0];gLab.appendChild(t);});
  }
  if(document.getElementById('cLetters').checked){
    const rr=curRuns();let i=0;
    rr.forEach((rn,j)=>{const mid=i+Math.floor((rn[1]-1)/2);i+=rn[1];
      if(playPos!==null&&i-1>playPos) return;
      const p=PATH[mid];const t=document.createElementNS(svgNS,'text');
      t.setAttribute('x',X0+HX*p[1]);t.setAttribute('y',Y0+DY*p[0]+8);t.setAttribute('text-anchor','middle');
      t.setAttribute('font-size','24');t.setAttribute('font-weight','700');t.setAttribute('font-family','monospace');
      t.setAttribute('fill',rn[0]=='G'?'#fff':'#ffd23f');t.setAttribute('stroke',rn[0]=='G'?'#063':'#000');t.setAttribute('stroke-width','1');
      t.textContent=KEY[rn[1]]||'?';gLab.appendChild(t);});
  }
}
// strip
const strip=document.getElementById('strip');
function buildStrip(){strip.innerHTML='';let li=0;
  for(const ch of WORDS){if(ch===' '){const s=document.createElement('span');s.className='gap';strip.appendChild(s);continue;}
    const s=document.createElement('span');s.textContent=ch;s.dataset.run=li;
    if(playPos!==null){let end=0;for(let j=0;j<=li;j++)end+=RUNS[j][1];if(end-1>playPos)s.classList.add('pending');}
    if(selRun===li)s.classList.add('sel');
    s.onclick=()=>{selRun=(selRun===+s.dataset.run)?null:+s.dataset.run;refresh();};strip.appendChild(s);li++;}}
function refresh(){paint();buildStrip();
  document.querySelectorAll('tr[data-run]').forEach(tr=>tr.classList.toggle('hl',+tr.dataset.run===selRun));}
document.querySelectorAll('tr[data-run]').forEach(tr=>tr.onclick=()=>{selRun=(selRun===+tr.dataset.run)?null:+tr.dataset.run;refresh();});
gCells.addEventListener('mousemove',e=>{const k=e.target.dataset&&e.target.dataset.k;if(!k){tip.style.display='none';return;}
  const i=pathIdx[k];let s;
  const [r,h]=k.split(',');
  if(i===undefined) s=`row ${r}, h ${h}: filler (outside ring 9) — ${cur[k]=='G'?'green':'black'}`;
  else{const rr=curRuns();let acc=0,j=0;for(;j<rr.length;j++){if(acc+rr[j][1]>i)break;acc+=rr[j][1];}
    const [rk,rj,rn]=ringOf[i];
    s=`ring ${rk}, cell ${rj+1}/${rn} · path #${i} · run ${j+1}: ${rr[j][0]=='G'?'green':'black'} ×${rr[j][1]} → ${KEY[rr[j][1]]||'?'}`;}
  tip.textContent=s;tip.style.display='block';const b=box.getBoundingClientRect();
  let x=e.clientX-b.left+14,y=e.clientY-b.top+14; if(x>b.width-330)x=b.width-330; tip.style.left=x+'px';tip.style.top=y+'px';});
gCells.addEventListener('mouseleave',()=>tip.style.display='none');
gCells.addEventListener('click',e=>{const k=e.target.dataset&&e.target.dataset.k;if(!k)return;
  if(editMode){cur[k]=cur[k]=='G'?'B':'G';syncDecoder();refresh();return;}
  const i=pathIdx[k];if(i===undefined)return;selRun=(selRun===runOf[i])?null:runOf[i];refresh();});
['cLetters','cPath','cRings','cDim'].forEach(id=>document.getElementById(id).onchange=refresh);
let timer=null;
document.getElementById('bPlay').onclick=function(){
  if(timer){clearInterval(timer);timer=null;this.textContent='▶ Play';return;}
  if(playPos===null||playPos>=PATH.length-1)playPos=-1;this.textContent='❚❚ Pause';
  const step=()=>{playPos++;refresh();if(playPos>=PATH.length-1){clearInterval(timer);timer=null;document.getElementById('bPlay').textContent='▶ Play';}};
  timer=setInterval(step,1000/(+document.getElementById('speed').value));};
document.getElementById('speed').oninput=()=>{if(timer){clearInterval(timer);timer=null;document.getElementById('bPlay').click();}};
document.getElementById('bReset').onclick=()=>{if(timer){clearInterval(timer);timer=null;document.getElementById('bPlay').textContent='▶ Play';}playPos=null;refresh();};
document.getElementById('bEdit').onclick=function(){editMode=!editMode;this.classList.toggle('on',editMode);};
document.getElementById('bRestore').onclick=()=>{cur=Object.assign({},orig);syncDecoder();refresh();};
// ---------- decoder
function getKey(){const s=document.getElementById('keyIn').value.toUpperCase().replace(/[^A-Z]/g,'');const k={};[...s].forEach((c,i)=>k[i+1]=c);return k;}
function decode(){const t=document.getElementById('decIn').value.trim().toUpperCase();let vals;
  if(/^[GB\s]+$/.test(t)){const s=t.replace(/\s/g,'');vals=[];let prev=null;for(const x of s){if(x===prev)vals[vals.length-1]++;else{vals.push(1);prev=x;}}}
  else vals=t.split(/[^0-9]+/).filter(Boolean).map(Number);
  const k=getKey();document.getElementById('decRuns').textContent=vals.join(' ')+`   (${vals.length} runs, ${vals.reduce((a,b)=>a+b,0)} cells)`;
  document.getElementById('decOut').textContent=vals.map(v=>k[v]||'?').join('');}
function syncDecoder(){document.getElementById('decIn').value=PATH.map(p=>cur[K(p[0],p[1])]).join('');decode();}
document.getElementById('bDec').onclick=decode;
document.getElementById('bDecPuzzle').onclick=()=>{cur=Object.assign({},orig);syncDecoder();refresh();};
// ---------- encoder
function ringCells(k){if(k===0)return[[0,0]];const W=[0,-2],dirs=[[-1,1],[0,2],[1,1],[1,-1],[0,-2],[-1,-1]];let r=W[0]*k,h=W[1]*k;const out=[];
  for(const d of dirs){for(let t=0;t<k;t++){out.push([r,h]);r+=d[0];h+=d[1];}}return out;}
function encode(){const k=getKey();const inv={};Object.entries(k).forEach(([n,c])=>{if(!(c in inv))inv[c]=+n;});
  const txt=document.getElementById('encIn').value.toUpperCase().replace(/[^A-Z]/g,'');
  const bad=[...txt].filter(c=>!(c in inv));const vals=[...txt].filter(c=>c in inv).map(c=>inv[c]);
  const total=vals.reduce((a,b)=>a+b,0);let K2=0;while(1+3*K2*(K2+1)<total)K2++;
  const seq=[];vals.forEach((v,i)=>{for(let t=0;t<v;t++)seq.push(i%2?'B':'G');});
  const cellsE=[];for(let r=0;r<=K2;r++)ringCells(r).forEach(c=>cellsE.push(c));
  const es=document.getElementById('encsvg');es.innerHTML='';
  const span=2*K2+1, sc=500/(span*2*HX), cx=260, cy=260;
  cellsE.forEach((c,i)=>{const p=document.createElementNS(svgNS,'polygon');const x=cx+HX*c[1]*sc,y=cy+DY*c[0]*sc;
    p.setAttribute('points',hexPts(x,y,RAD*sc));const col=i<seq.length?seq[i]:'X';
    p.setAttribute('fill',col=='G'?GREEN:col=='B'?'#000':'#555');p.setAttribute('stroke',col=='G'?'#000':GREEN);p.setAttribute('stroke-width',Math.max(.5,sc));es.appendChild(p);});
  document.getElementById('encStat').textContent=`${vals.length} letters → ${total} cells, rings 0–${K2} (${1+3*K2*(K2+1)} cells; ${1+3*K2*(K2+1)-total} grey padding)`+(bad.length?`; skipped: ${[...new Set(bad)].join('')}`:'');}
document.getElementById('bEnc').onclick=encode;
document.getElementById('keyIn').oninput=()=>{decode();refresh();};
refresh();decode();encode();
</script>
</body>
</html>
'''

runseq = ' '.join(f'{c}{n}' for c, n in runs)
valseq = ' '.join(f'{n}={KEY[n]}' for _, n in runs)
rep = {
    '__RUNS_TABLE__': runs_table(),
    '__GRID__': esc(grid_text()),
    '__RING_TABLE__': ring_table(),
    '__RUNSEQ__': esc(runseq),
    '__VALSEQ__': esc(valseq),
    '__KEYA__': keyA, '__KEYB__': keyB,
    '__PATHSTR__': pathstr,
    '__JCELLS__': json.dumps(jcells, separators=(',', ':')),
    '__JPATH__': json.dumps(jpath, separators=(',', ':')),
    '__JRUNS__': json.dumps(jruns, separators=(',', ':')),
    '__JKEY__': json.dumps({str(k): v for k, v in KEY.items()}),
    '__WORDS__': WORDS,
}
out = HTML
for k, v in rep.items():
    out = out.replace(k, v)
open('index.html', 'w').write(out)
print('wrote index.html', len(out))
