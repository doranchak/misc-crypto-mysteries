"""Build ../index.html from work/solution.json.  Run: /opt/homebrew/bin/python3.11 work/build_report.py"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sol = json.load(open(os.path.join(HERE, 'solution.json')))
grid, words, key, st = sol['grid'], sol['words'], sol['key'], sol['stats']

COL = {'R': ('red', '#ff0000', '#fff'), 'O': ('orange', '#ffc000', '#222'), 'Y': ('yellow', '#ffff00', '#222'),
       'G': ('green', '#00b050', '#fff'), 'B': ('blue', '#0070c0', '#fff'), 'P': ('purple', '#7030a0', '#fff'),
       'W': ('white', '#ffffff', '#222')}
counts = {c: ''.join(grid).count(c) for c in COL}

def key_rows():
    out = []
    for c in 'ROYGBPW':
        name, bg, fg = COL[c]
        out.append(f'<tr><td><span class="sw" style="background:{bg}"></span> {name}</td>'
                   f'<td class="mono big">{" ".join(key[c])}</td><td>{counts[c]}</td></tr>')
    return '\n'.join(out)

def static_grid(cells, cls='sgrid', letters=None):
    out = [f'<div class="{cls}">']
    for i, c in enumerate(cells):
        name, bg, fg = COL[c]
        t = letters[i] if letters else ''
        out.append(f'<span style="background:{bg};color:{fg}">{t}</span>')
    out.append('</div>')
    return ''.join(out)

S = ''.join(grid)
plain = ''.join(words)
rep = st['repeats']

data_js = json.dumps({'grid': grid, 'words': words, 'key': key,
                      'colours': {c: [COL[c][0], COL[c][1], COL[c][2]] for c in COL}})

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Geocache colour grid (GC6B94X): solved</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
@media (prefers-color-scheme: dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2516}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1060px;margin:0 auto;padding:0 24px}} header{{padding-top:28px}} main{{padding-bottom:80px}}
h1{{font-size:26px;margin:0 0 4px}} h1 .sub{{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}}
h2{{font-size:20px;margin:0 0 6px}} h3{{font-size:16px;margin:18px 0 4px}} section{{margin-top:36px}} a{{color:var(--accent)}} p{{margin:6px 0 10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}}
.plain{{font:600 16px/1.6 var(--mono);background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 20px;margin:12px 0;white-space:pre-wrap}}
.coords{{font:700 22px/1.4 var(--mono);color:var(--good)}}
.mono{{font-family:var(--mono)}} .muted{{color:var(--muted)}} .small{{font-size:13px}} .big{{font-size:17px;font-weight:600}}
.figs{{display:flex;gap:22px;flex-wrap:wrap;align-items:flex-start}}
figure.photo{{margin:10px 0}} figure.photo img{{max-width:100%;border:1px solid var(--line);border-radius:8px;background:#fff}} figure.photo figcaption{{font-size:13px;color:var(--muted);max-width:420px}}
table.t{{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);margin:8px 0}}
table.t td,table.t th{{border:1px solid var(--line);padding:5px 10px;text-align:left;vertical-align:top}}
table.t th{{background:var(--soft);font-size:13px;color:var(--muted)}}
.sw{{display:inline-block;width:16px;height:16px;border:1px solid #888;vertical-align:-3px;border-radius:3px}}
ul,ol{{margin:6px 0 10px;padding-left:22px}} li{{margin:4px 0}}
.sgrid{{display:inline-grid;grid-template-columns:repeat(10,22px);gap:0;border:1px solid #000;margin:6px 0}}
.sgrid span{{width:22px;height:22px;font:700 12px/22px var(--mono);text-align:center}}
.seq{{font:13px/1.9 var(--mono);word-break:break-all}}
.seq span{{display:inline-block;width:15px;text-align:center;border-radius:2px}}
/* visualiser */
.viz{{display:flex;gap:26px;flex-wrap:wrap;align-items:flex-start}}
#vgrid{{display:grid;grid-template-columns:repeat(10,40px);border:2px solid #000;user-select:none}}
#vgrid div{{width:40px;height:40px;display:flex;align-items:center;justify-content:center;font:700 17px var(--mono);cursor:pointer;position:relative;transition:opacity .15s, box-shadow .15s}}
#vgrid div.dim{{opacity:.18}}
#vgrid div.hl{{box-shadow:inset 0 0 0 3px #000}}
#vgrid div.cur{{box-shadow:inset 0 0 0 4px #e11d48}}
.ctrl button,.tool button{{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:4px 6px 4px 0}}
.ctrl button:hover,.tool button:hover{{border-color:var(--accent)}}
.ctrl button.on{{border-color:var(--accent);background:var(--warn-soft)}}
.ctrl label{{margin-right:12px;font-size:14px}}
#vinfo{{font:14px/1.6 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 12px;min-height:5.2em;margin-top:8px;max-width:520px}}
.wchips{{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0;max-width:520px}}
.wchips span{{font:600 13px var(--mono);border:1px solid var(--line);background:var(--panel);border-radius:5px;padding:2px 7px;cursor:pointer}}
.wchips span.on{{border-color:var(--accent);background:var(--warn-soft)}}
.tool{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}}
.tool h3{{margin-top:0}}
.tool textarea,.tool input[type=text]{{width:100%;font:15px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}}
.tool .out{{font:600 14px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:10px 0 4px;white-space:pre-wrap;min-height:2.2em}}
.tgrid{{display:inline-grid;border:1px solid #000;margin:8px 0}}
.tgrid span{{width:24px;height:24px;font:700 12px/24px var(--mono);text-align:center}}
.tgrid span.unk{{background:repeating-linear-gradient(45deg,#ccc,#ccc 4px,#eee 4px,#eee 8px);color:#a00}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:6px;margin:10px 0}}
</style>
</head>
<body>
<header>
<h1>Geocache colour grid: “Supercolourfragmentlisttextbealocation”<span class="sub">Posted to r/codes as
<a href="https://www.reddit.com/r/codes/comments/hepcds/can_anyone_get_words_or_gps_co_ordinates_from/">“Can anyone get words or GPS co ordinates from this thing??? Nobody can solve!”</a>
by u/GarthVader101 (23 June 2020). The puzzle is geocache
<a href="https://www.geocaching.com/geocache/GC6B94X">GC6B94X</a> (West Midlands, UK).</span></h1>
<div class="status">Solved: each colour stands for a small group of letters, and the grid spells the final coordinates in words</div>
</header>
<main>

<section>
<h2>Answer</h2>
<p>Read the grid row by row, left to right, and replace each colour with one of its letters (key below). The 120 cells spell:</p>
<div class="plain">{' '.join(words)}</div>
<div class="coords">N 52° 20.140′ &nbsp;W 001° 55.839′</div>
<p class="small muted">Decimal: {sol["lat"]:.6f}, {sol["lon"]:.6f}. On OpenStreetMap this is Storrage Lane near Rowney Green, in Alvechurch
parish (Bromsgrove, Worcestershire), which is in England's West Midlands region. The cache page lists “Livestock nearby”, which fits farmland.</p>
<div class="note"><b>Not checked against the cache's checker.</b> The cache page now says “The Geo-checker for this cache has been temporarily
removed”, and the posted coordinates are only shown to logged-in users, so the 2-mile rule for mystery caches could not be checked either.
The reading is the only one that fits the colours (see <a href="#how">how it was found</a>), so we are confident in it anyway.
Cells 63–66 are green-green-red-orange, which reads WEST and also ZERO under this key; both mean W 001°.</div>
</section>

<section>
<h2>The puzzle and its source</h2>
<div class="figs">
<figure class="photo"><img src="reddit-photo.jpg" width="330" alt="Phone photo of a computer screen showing the geocache description: a 10 by 12 grid of coloured squares, a geochecker badge reading 2 correct and 8 wrong, and the encrypted hint">
<figcaption>The photo u/GarthVader101 posted (screen photo; the colours shift towards the bottom because of the monitor's viewing angle).
The geochecker badge shows 2 correct and 8 wrong attempts at that time.</figcaption></figure>
<figure class="photo"><img src="grid_original.png" width="201" style="image-rendering:pixelated;width:241px" alt="The original 10 by 12 grid image of flat coloured squares">
<figcaption>The original 201×241 image from the cache page. All of the analysis uses this file: every cell is exactly 20 px of one flat colour.
The seven colours are Microsoft Office's “Standard Colors” plus white, so the grid was probably coloured in a spreadsheet and saved with Paint.NET 3.5.11
(the file's software tag).</figcaption></figure>
</div>
<p>In the thread, the original poster gave the cache link (<a href="https://www.geocaching.com/geocache/GC6B94X">GC6B94X</a>). Its public page lists:</p>
<table class="t">
<tr><th>Name</th><td><b>Supercolourfragmentlisttextbealocation</b> (Mystery / Unknown cache)</td></tr>
<tr><th>Owner</th><td>Farorian Lemon</td></tr>
<tr><th>Hidden</th><td>13 February 2016 · Difficulty 5 / Terrain 2 · small container · “Dogs allowed”, “Livestock nearby”</td></tr>
<tr><th>Description</th><td>Only the grid image, plus “The Geo-checker for this cache has been temporarily removed.”</td></tr>
<tr><th>Hint (ROT13)</th><td class="mono">Nyrk QrYnetr jnf abg unezrq va gur znxvat bs guvf pnpur</td></tr>
<tr><th>Decoded hint</th><td>“Alex DeLarge was not harmed in the making of this cache” (Alex DeLarge is the narrator of <i>A Clockwork Orange</i>)</td></tr>
<tr><th>Logs</th><td>2 “Found it”, 2 notes, 1 owner maintenance (counts shown on the public page)</td></tr>
</table>
</section>

<section>
<h2>The key</h2>
<p>Each colour stands for a short list of letters. Every letter in the table occurs in the message. The six letters B, J, P, Q, X and Z never occur, so their colours are unknown.</p>
<table class="t"><tr><th>colour</th><th>letters</th><th>cells</th></tr>
{key_rows()}
</table>
<p><b>The title explains the method.</b> “Supercolourfragmentlisttextbealocation” is <i>Supercalifragilisticexpialidocious</i> with the syllables swapped:
super · <b>colour</b> · <b>fragment</b> · <b>list</b> · <b>text</b> · <b>be a</b> · <b>location</b>.
Each colour is a fragment of the letter list, and the text is a location.</p>
<p><b>The hint gives the first word away.</b> The message opens with <span class="mono">CLOCK</span>WISE, and C, O, C and K are all orange: a
“clock-work orange”. Alex DeLarge “was not harmed” because the word is <i>clockwise</i>, not <i>clockwork</i>. This reading of the hint is ours. As far as we
can tell, CLOCKWISE fills the 9 cells before NORTH, bringing the text to exactly 10 × 12 = 120 letters. It does not change the coordinates.
(It could also be an instruction for the search on site; we can't tell.)</p>
</section>

<section>
<h2>Visualiser</h2>
<p>Hover over a cell to see its letter, its colour's letter group and the word it belongs to. Click a word to highlight it, or step through the reading order.</p>
<div class="viz">
<div>
<div id="vgrid"></div>
<div class="ctrl" style="margin-top:8px">
<label><input type="checkbox" id="vLetters" checked> letters</label>
<label><input type="checkbox" id="vWords"> word borders</label><br>
<button id="vPrev">◀ step</button><button id="vNext">step ▶</button><button id="vPlay">▶ play</button><button id="vReset">reset</button>
</div>
</div>
<div>
<div class="ctrl">Show one colour only:<br><span id="vColBtns"></span></div>
<div class="wchips" id="vChips"></div>
<div id="vinfo">Hover over a cell…</div>
</div>
</div>
</section>

<section id="how">
<h2>How it was found</h2>
<ol>
<li><b>Exact transcription.</b> The cell colours were read from the original PNG (above), not the phone photo. Counts:
{', '.join(f'{COL[c][0]} {counts[c]}' for c in 'GOYBRWP')}.
<div class="figs">{static_grid(S)}</div></li>
<li><b>Not a shape puzzle.</b> Of the 84 same-colour regions, 64 are single cells, so the colours do not form Tetris pieces or other blocks.</li>
<li><b>The grid reads across, not down.</b> Neighbours along a row depend on each other much more than chance allows. Neighbours down a column do not.
<table class="t"><tr><th></th><th>mutual information</th><th>shuffle null (median / 99th pct)</th><th>p</th></tr>
<tr><td>left → right neighbours</td><td>{st["h_mi"]:.3f} bits</td><td>{st["h_null_median"]:.3f} / {st["h_null_99"]:.3f}</td><td>&lt; 0.0003</td></tr>
<tr><td>top → bottom neighbours</td><td>{st["v_mi"]:.3f} bits</td><td>{st["v_null_median"]:.3f}</td><td>{st["v_p"]:.2f}</td></tr></table>
<span class="small muted">The null shuffles each column separately (3,000 times), keeping each column's colour mix. Yellow never follows yellow and blue never
follows blue along a row (0 of 20 each), but both repeat down columns. That points to a text written in rows.</span></li>
<li><b>Two long repeats.</b> Read row by row, the colour string contains <span class="mono">{rep[0]["run"]}</span> twice and
<span class="mono">{rep[1]["run"]}</span> twice, 50 cells apart. In 500 shuffles of the same colours, the longest repeat was never longer than 8.
Lined up, the two passages differ only by two extra cells in the second one:
<div class="seq" id="repeatAlign"></div>
That looks like one phrase used twice, with a word two letters longer the second time. In the answer, it is
MINUTESAND<u>ONE</u>HUNDREDAND and MINUTESAND<u>EIGHT</u>HUNDREDAND.
The third repeat, <span class="mono">{rep[2]["run"]}</span>, is DEGREE in DEGREES and DEGREE.</li>
<li><b>A free search for the key cannot work.</b> With 26 letters spread over 7 colours, many keys turn 120 cells into English-looking text.
A simulated-annealing solver (work/groupsolve.c, 5-gram scoring) beat the true key on a planted control with nonsense such as
“HISDEFINITIMABLES…”, and splitting the alphabet into seven blocks gave no readable result either (work/enumsplit.c). So the next step was a crib.</li>
<li><b>Crib: coordinates written in words.</b> The title says the text is a location, and the repeat suggested number words. A depth-first search
split the colour string into words from a small vocabulary (number words, NORTH/WEST, DEGREES, MINUTES, AND, POINT…), requiring every letter to
keep one colour. From cell 9 onward, exactly two splits cover the rest of the grid, and they differ only in WEST/ZERO.
<div class="plain small">{'<br>'.join(html.escape(s) for s in sol["segmentations"])}</div>
That fixes 20 letters with no conflicts across 111 cells. Shuffled grids with the same colour counts don't come close: in 200 shuffles the longest stretch that splits into these words was 40 cells (median 30), against all 111 here (work/null_segment.py).</li>
<li><b>The first nine cells.</b> Under that key, cells 1–9 (<span class="mono">{S[:9]}</span>) fit only two dictionary words:
{' and '.join(sol["preamble_hits"])}. CLOCKWISE needs C and K orange and L yellow, which no other cell contradicts, and it matches the Clockwork Orange hint.</li>
</ol>
</section>

<section>
<h2>Ideas that don't fit</h2>
<ul>
<li><b>Undertale's Multicolor Tile Puzzle</b> (suggested by u/King_Eris_ and u/kai_okami). The seven colours do match Undertale's tiles, with white
for pink. But under the game's rules (red wall, yellow pushes you back, blue electrified next to yellow or deadly while you smell of orange,
purple slides you and gives lemon scent) <b>there is no route</b> from any edge to the opposite edge: rows 4–5 and 9–10 form solid walls. Relaxed rule sets
give hundreds of routes, never a single answer, and a route would not give coordinates anyway (work/undertale_maze.py).</li>
<li><b>Hexahue</b> (u/Nic_P). Hexahue letters are 2×3 blocks that use each of red, green, blue, yellow, cyan and magenta once. This grid has orange and
purple, no cyan or magenta, and its 2×3 blocks repeat colours. The original poster had already ruled it out.</li>
<li><b>Piet</b> (u/TheHacker995). Piet uses 18 fixed colours (six hues in three shades) plus black and white. This orange (#FFC000), green (#00B050) and blue (#0070C0) are not among
them, and the grid has no black.</li>
<li><b>One number per colour</b> (u/xChao5x). This was close: each colour does stand for something, but for a group of letters, not a digit.
The original poster's objection, that seven colours are too few, is answered by spelling the numbers out.</li>
<li>Also checked and rejected: primary-colour layers (red/yellow/blue split), colour pairs or triples as Polybius or base-7 codes (pair and triple
frequencies are at chance in every reading order), melody shapes (Beethoven's Ninth for Alex), and spiral or column reading orders.</li>
</ul>
</section>

<section>
<h2>Encode / decode</h2>
<div class="tool">
<h3>Encode text as a colour grid</h3>
<p class="small muted">Letters only; spaces and punctuation are dropped. B, J, P, Q, X and Z have no known colour and are drawn hatched.</p>
<textarea id="encIn" rows="2">CLOCKWISE NORTH FIFTY TWO DEGREES TWENTY MINUTES AND ONE HUNDRED AND FORTY WEST ONE DEGREE FIFTY FIVE MINUTES AND EIGHT HUNDRED AND THIRTY NINE</textarea>
<div>Width <input type="number" id="encW" value="10" min="1" max="40" style="width:60px"> <button id="encBtn">Encode</button></div>
<div id="encGrid"></div>
<div class="out" id="encOut"></div>
</div>
<div class="tool">
<h3>Decode a colour grid</h3>
<p class="small muted">Colour letters R O Y G B P W, read row by row (spaces and line breaks are ignored). The decoder lists each cell's letter group and
then splits the string into words from the vocabulary. With the cache's key it only allows the letters above. Without a key it looks
for any consistent key, which is how the puzzle was solved.</p>
<textarea id="decIn" rows="6">{chr(10).join(' '.join(r) for r in grid)}</textarea>
<div>Vocabulary (edit freely):</div>
<input type="text" id="decVocab" value="CLOCKWISE ANTICLOCKWISE NORTH SOUTH EAST WEST DEGREES DEGREE MINUTES MINUTE POINT DOT AND ZERO OH ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN FIFTEEN SIXTEEN SEVENTEEN EIGHTEEN NINETEEN TWENTY THIRTY FORTY FIFTY SIXTY SEVENTY EIGHTY NINETY HUNDRED THOUSAND">
<div><label><input type="radio" name="decMode" value="key" checked> use the cache's key</label>
<label><input type="radio" name="decMode" value="free"> unknown key (consistency only)</label>
<button id="decBtn">Decode</button></div>
<div class="out" id="decOut"></div>
</div>
</section>

<section>
<h2>Files</h2>
<ul class="small">
<li><span class="mono">grid_original.png</span>: the cache-page image (<a href="https://s3.amazonaws.com/gs-geo-images/d2cbe2e5-d262-4f03-9249-e7493ee4cfa7.png">source</a>); <span class="mono">reddit-photo.jpg</span>: the r/codes photo, reduced.</li>
<li><span class="mono">work/solve.py</span>: transcribes the PNG, runs the statistics, finds the repeats, segments the words, derives the key and writes <span class="mono">work/solution.json</span>.</li>
<li><span class="mono">work/null_segment.py</span>: the shuffle test for the word split. <span class="mono">work/undertale_maze.py</span>: the Undertale rule test. <span class="mono">work/groupsolve.c</span>, <span class="mono">work/enumsplit.c</span>: the key searches that failed (kept to document why a crib was needed).</li>
<li><span class="mono">work/build_report.py</span>: builds this page.</li>
</ul>
<p class="small muted">Sources: the <a href="https://www.reddit.com/r/codes/comments/hepcds/can_anyone_get_words_or_gps_co_ordinates_from/">r/codes thread</a> by u/GarthVader101
(comments read through the Arctic Shift and PullPush archives);
<a href="https://www.geocaching.com/geocache/GC6B94X">GC6B94X cache page</a> (read 1 December 2026);
<a href="https://undertale.wiki/w/Multicolor_Tile_Puzzle">Undertale wiki: Multicolor Tile Puzzle</a>; OpenStreetMap Nominatim for the place name.</p>
</section>
</main>
<script>
const D={data_js};
const ORDER="ROYGBPW";
const L2C={{}}; for(const c in D.key) for(const l of D.key[c]) L2C[l]=c;
const cells=D.grid.join("").split("");
const plain=D.words.join("");
const wordOf=[]; {{let i=0; D.words.forEach((w,k)=>{{for(let j=0;j<w.length;j++) wordOf[i++]=k;}});}}
const wordStart=[]; {{let i=0; D.words.forEach(w=>{{wordStart.push(i); i+=w.length;}});}}
const $=id=>document.getElementById(id);
// ---------- visualiser ----------
const vg=$("vgrid"); const vdivs=[];
cells.forEach((c,i)=>{{const d=document.createElement("div"); const col=D.colours[c]; d.style.background=col[1]; d.style.color=col[2];
  d.textContent=plain[i]; d.dataset.i=i; vg.appendChild(d); vdivs.push(d);
  d.addEventListener("mouseenter",()=>info(i)); d.addEventListener("click",()=>selectWord(wordOf[i]));}});
let selWord=-1, selCol=null, cur=-1, timer=null;
function info(i){{const c=cells[i]; const w=D.words[wordOf[i]];
  $("vinfo").innerHTML=`cell ${{i+1}} (row ${{Math.floor(i/10)+1}}, column ${{i%10+1}})<br>colour: <b>${{D.colours[c][0]}}</b> = {{${{D.key[c].split("").join(", ")}}}}<br>letter: <b>${{plain[i]}}</b> &nbsp; word ${{wordOf[i]+1}}: <b>${{w}}</b> (letter ${{i-wordStart[wordOf[i]]+1}} of ${{w.length}})`;}}
function paint(){{vdivs.forEach((d,i)=>{{
  d.textContent=$("vLetters").checked?plain[i]:"";
  let dim=false; if(selCol&&cells[i]!==selCol) dim=true; if(selWord>=0&&wordOf[i]!==selWord) dim=true; if(cur>=0&&i>cur) dim=true;
  d.classList.toggle("dim",dim); d.classList.toggle("hl",selWord>=0&&wordOf[i]===selWord); d.classList.toggle("cur",i===cur);
  if($("vWords").checked){{const s=wordStart.includes(i); d.style.borderLeft=s?"3px solid #000":"0";}} else d.style.borderLeft="0";}});
  [...$("vChips").children].forEach((s,k)=>s.classList.toggle("on",k===selWord));
  [...$("vColBtns").children].forEach(b=>b.classList.toggle("on",b.dataset.c===selCol));}}
function selectWord(k){{selWord=(selWord===k)?-1:k; paint();}}
D.words.forEach((w,k)=>{{const s=document.createElement("span"); s.textContent=w; s.onclick=()=>selectWord(k); $("vChips").appendChild(s);}});
ORDER.split("").forEach(c=>{{const b=document.createElement("button"); b.dataset.c=c; b.innerHTML=`<span class="sw" style="background:${{D.colours[c][1]}}"></span> ${{D.key[c]}}`;
  b.onclick=()=>{{selCol=(selCol===c)?null:c; paint();}}; $("vColBtns").appendChild(b);}});
$("vLetters").onchange=paint; $("vWords").onchange=paint;
function stepTo(n){{cur=Math.max(-1,Math.min(cells.length-1,n)); if(cur>=0) info(cur); paint();}}
$("vNext").onclick=()=>stepTo(cur+1); $("vPrev").onclick=()=>stepTo(cur-1);
$("vReset").onclick=()=>{{clearInterval(timer);timer=null;$("vPlay").textContent="▶ play";selWord=-1;selCol=null;stepTo(-1);}};
$("vPlay").onclick=()=>{{if(timer){{clearInterval(timer);timer=null;$("vPlay").textContent="▶ play";return;}}
  if(cur>=cells.length-1) cur=-1; $("vPlay").textContent="❚❚ pause";
  timer=setInterval(()=>{{if(cur>=cells.length-1){{clearInterval(timer);timer=null;$("vPlay").textContent="▶ play";return;}} stepTo(cur+1);}},140);}};
paint();
// ---------- repeat alignment ----------
(function(){{const S=cells.join(""); const a=S.slice(35,60), b=S.slice(85,110);
  const al=[a.slice(0,14),"··",a.slice(14)].join(""); const bl=b;
  const row=(s,t)=>`<div><span style="display:inline-block;width:8.5em;text-align:left">${{t}}</span>`+s.split("").map(ch=>ch==="·"?`<span>·</span>`:`<span style="background:${{D.colours[ch][1]}};color:${{D.colours[ch][2]}}">${{ch}}</span>`).join("")+"</div>";
  $("repeatAlign").innerHTML=row(al,"cells 36–60 ")+row(bl,"cells 86–110");}})();
// ---------- encoder ----------
$("encBtn").onclick=()=>{{const t=$("encIn").value.toUpperCase().replace(/[^A-Z]/g,""); const w=Math.max(1,+$("encW").value||10);
  const g=document.createElement("div"); g.className="tgrid"; g.style.gridTemplateColumns=`repeat(${{w}},24px)`; let s="", unk=new Set();
  for(const ch of t){{const c=L2C[ch]; const sp=document.createElement("span");
    if(c){{sp.style.background=D.colours[c][1]; sp.style.color=D.colours[c][2]; s+=c;}} else {{sp.className="unk"; s+="?"; unk.add(ch);}}
    sp.textContent=ch; g.appendChild(sp);}}
  $("encGrid").innerHTML=""; $("encGrid").appendChild(g);
  let rows=[]; for(let i=0;i<s.length;i+=w) rows.push(s.slice(i,i+w).split("").join(" "));
  $("encOut").textContent=rows.join("\\n")+(unk.size?`\\n\\nNo known colour for: ${{[...unk].join(", ")}}`:"");}};
// ---------- decoder ----------
const NUM={{ZERO:0,OH:0,ONE:1,TWO:2,THREE:3,FOUR:4,FIVE:5,SIX:6,SEVEN:7,EIGHT:8,NINE:9,TEN:10,ELEVEN:11,TWELVE:12,THIRTEEN:13,FOURTEEN:14,FIFTEEN:15,SIXTEEN:16,SEVENTEEN:17,EIGHTEEN:18,NINETEEN:19,TWENTY:20,THIRTY:30,FORTY:40,FIFTY:50,SIXTY:60,SEVENTY:70,EIGHTY:80,NINETY:90}};
function kind(w){{ if(w==="ZERO"||w==="OH") return "zero"; const v=NUM[w]; if(v===undefined) return null;
  return v<10?"unit":(v<20?"teen":"tens"); }}
function parseCoords(ws){{// number words -> numbers (ONE HUNDRED AND FORTY = 140; FIFTY TWO = 52; ZERO stands alone)
  const toks=[]; let i=0;
  while(i<ws.length){{ const k0=kind(ws[i]);
    if(k0===null){{ toks.push(ws[i]); i++; continue; }}
    if(k0==="zero"){{ toks.push(0); i++; continue; }}
    let cur=0, last=null;
    while(i<ws.length){{ const w=ws[i], k=kind(w);
      if(k==="unit"&&(last===null||last==="tens"||last==="hundred")){{ cur+=NUM[w]; last="unit"; i++; }}
      else if((k==="teen"||k==="tens")&&(last===null||last==="hundred")){{ cur+=NUM[w]; last=k; i++; }}
      else if(w==="HUNDRED"&&last==="unit"){{ cur*=100; last="hundred"; i++; }}
      else if(w==="AND"&&last==="hundred"&&i+1<ws.length&&["unit","teen","tens"].includes(kind(ws[i+1]))){{ i++; }}
      else break; }}
    toks.push(cur); }}
  return toks;}}
function fmt(toks){{const out=[]; for(let i=0;i<toks.length;i++){{const t=toks[i];
  if((t==="NORTH"||t==="SOUTH"||t==="EAST"||t==="WEST")&&typeof toks[i+1]==="number"&&/^DEGREES?$/.test(toks[i+2]||"")&&typeof toks[i+3]==="number"&&/^MINUTES?$/.test(toks[i+4]||"")&&(toks[i+5]==="AND"||toks[i+5]==="POINT")&&typeof toks[i+6]==="number"){{
    out.push(`${{t[0]}} ${{String(toks[i+1]).padStart(t[0]==="E"||t[0]==="W"?3:2,"0")}}° ${{String(toks[i+3]).padStart(2,"0")}}.${{String(toks[i+6]).padStart(3,"0")}}′`); i+=6; }} }}
  return out.join("  ");}}
$("decBtn").onclick=()=>{{
  const S=$("decIn").value.toUpperCase().replace(/[^ROYGBPW]/g,""); const vocab=[...new Set($("decVocab").value.toUpperCase().split(/[^A-Z]+/).filter(Boolean))];
  const mode=document.querySelector("input[name=decMode]:checked").value; let lines=[];
  lines.push(`${{S.length}} cells`); if(mode==="key"){{ lines.push("letter groups per cell: "+S.split("").map(c=>"["+D.key[c]+"]").join(" ").slice(0,400)+(S.length>40?" …":"")); }}
  const sols=[]; let nodes=0;
  function dfs(pos,m,acc){{ if(sols.length>=50||nodes>2e6) return; nodes++; if(pos===S.length){{sols.push(acc.slice()); return;}}
    for(const w of vocab){{ if(pos+w.length>S.length) continue; const added=[]; let ok=true;
      for(let i=0;i<w.length;i++){{ const ch=w[i], c=S[pos+i];
        if(mode==="key"){{ if(L2C[ch]!==undefined){{ if(L2C[ch]!==c){{ok=false;break;}} continue; }} }}
        if(m[ch]!==undefined){{ if(m[ch]!==c){{ok=false;break;}} }} else {{ m[ch]=c; added.push(ch); }} }}
      if(ok){{ acc.push(w); dfs(pos+w.length,m,acc); acc.pop(); }} for(const ch of added) delete m[ch]; }} }}
  let start=0; for(start=0;start<Math.min(S.length,40);start++){{ dfs(start,{{}},[]); if(sols.length) break; }}
  if(!sols.length){{ lines.push("\\nNo split of the whole string (or of any tail starting in the first 40 cells) into vocabulary words."); }}
  else {{ lines.push(`\\nComplete splits from cell ${{start+1}} on: ${{sols.length}}${{sols.length>=50?" (stopped at 50)":""}}`+(start?` (cells 1–${{start}} = ${{S.slice(0,start)}} left over)`:""));
    sols.slice(0,12).forEach(s=>{{ lines.push("• "+s.join(" ")); const c=fmt(parseCoords(s)); if(c) lines.push("    → "+c); }}); }}
  $("decOut").textContent=lines.join("\\n");}};
$("encBtn").click(); $("decBtn").click();
</script>
</body>
</html>
'''
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote', os.path.join(ROOT, 'index.html'), len(page))
