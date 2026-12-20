"""Build index.html for the semicircle-script report.

Run from the report folder:
  /opt/homebrew/bin/python3.11 -I work/make_images.py
  /opt/homebrew/bin/python3.11 -I work/build_report.py
"""
import html, json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import data  # noqa: E402

geom = json.load(open(os.path.join(ROOT, 'results', 'geometry.json')))
post = json.load(open(os.path.join(ROOT, 'src', 'post_arcticshift.json')))['data'][0]
comments = json.load(open(os.path.join(ROOT, 'src', 'comments_arcticshift.json')))['data']

E = html.escape


def utc(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')


PLAIN_ROWS = ['GOOD JOB, REDDIT USER.', 'SPHINX OF BLACK QUARTZ, JUDGE MY VOW.', 'HAVE A NICE DAY.', 'SESQUIPEDALIANISM.']

# ---------- results files ----------
glyph_json = {k: {'marks': [{'type': t, 'pos': p} for t, p in v[0]], 'confidence': v[1], 'seen_in': v[2],
                  'roman_value': data.ROMAN.get(k)} for k, v in data.GLYPHS.items()}
json.dump(glyph_json, open(os.path.join(ROOT, 'results', 'glyph_table.json'), 'w'), indent=1)
trans = [{'word': w, 'row': r, 'semicircles': [{'slot': s, 'letter': l, 'marks': m, 'note': n} for s, l, m, n in semis]}
         for w, r, semis in data.FIGURES]
json.dump(trans, open(os.path.join(ROOT, 'results', 'transcription.json'), 'w'), indent=1)
with open(os.path.join(ROOT, 'results', 'plaintext.txt'), 'w') as fh:
    fh.write('\n'.join(PLAIN_ROWS) + '\n')

# ---------- comment table ----------
crow = []
for c in comments:
    body = c['body']
    if c['author'] == 'AutoModerator':
        body = '(standard r/codes AutoModerator reminder)'
    crow.append(f"<tr><td>{E(utc(c['created_utc']))}</td><td>u/{E(c['author'])}</td>"
                f"<td><a href=\"https://www.reddit.com/r/codes/comments/1b4bm00/comment/{E(c['id'])}/\">{E(c['id'])}</a></td>"
                f"<td>{E(body).replace(chr(10), '<br>')}</td></tr>")
comment_rows = '\n'.join(crow)

# ---------- figure-by-figure tables ----------
fig_html = []
for i, (word, row, semis) in enumerate(data.FIGURES, 1):
    key = 'LAST' if word == 'SESQUIPEDALIANISM' else word
    rows = []
    n = 0
    for slot, letter, marks, note in semis:
        n += 1
        where = data.ORDER_TEXT.get(slot, 'outer loop')
        rows.append(f"<tr><td>{n}</td><td><b>{E(letter)}</b></td><td>{E(where)}</td><td><code>{E(marks)}</code></td><td>{E(note)}</td></tr>")
    drawn = sum(1 for s in semis if s[0] != 'loop') + sum(1 for s in semis if s[0] == 'loop' and len(s[1]) <= 3)
    if word == 'SESQUIPEDALIANISM':
        drawn = '17 (4 traced)'
    fig_html.append(f"""
<div class="fig" id="fig-{E(key)}">
 <h3>Figure {i}: {E(word)} <span class="dim">(row {row}, {len(word)} letters, semicircles: {drawn})</span></h3>
 <div class="figrow"><img src="img/fig_{E(key)}.jpg" alt="figure {E(word)}" loading="lazy">
 <table class="t"><tr><th>#</th><th>letter</th><th>where</th><th>marks (lower-left → upper-right)</th><th>note</th></tr>
 {''.join(rows)}</table></div>
</div>""")
fig_html = '\n'.join(fig_html)

# ---------- glyph table ----------
CONF = {'clear': 'two or more matching copies', 'single': 'one clean copy', 'tentative': 'crowded figure only',
        'none': 'not identified'}
grow = []
for L in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    marks, conf, seen = data.GLYPHS[L]
    code = ' '.join(f'{t}' for t, p in marks) or '—'
    if len(marks) == 1 and marks[0][0] == 'd':
        code += {0.25: ' (near lower-left end)', 0.5: ' (middle)', 0.84: ' (near upper-right end)'}[marks[0][1]]
    rv = data.ROMAN.get(L, '')
    grow.append(f"<tr class=\"c-{conf}\"><td class=\"big\">{L}</td><td><svg class=\"gl\" data-letter=\"{L}\" viewBox=\"-60 -60 120 120\"></svg></td>"
                f"<td><code>{E(code)}</code></td><td>{E(conf)}</td><td>{E(seen)}</td><td>{rv}</td></tr>")
glyph_rows = '\n'.join(grow)

roman_rows = ''.join(f"<tr><td>{v}</td><td>{', '.join(k for k, x in data.ROMAN.items() if x == v)}</td></tr>"
                     for v in sorted(set(data.ROMAN.values())))

JS_DATA = json.dumps({'geom': geom, 'glyphs': {k: {'marks': v[0], 'conf': v[1]} for k, v in data.GLYPHS.items()}})

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Semicircle word-figures: "First post here, hope this one is hard to crack" (r/codes 1b4bm00)</title>
<style>
:root{{--ink:#1d2330;--dim:#667;--acc:#b3261e;--bg:#fbfaf7;--card:#fff;--line:#ddd}}
body{{font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:var(--bg);margin:0}}
main{{max-width:1080px;margin:0 auto;padding:24px 20px 80px}}
h1{{font-size:1.7em;margin:.2em 0}} h2{{margin-top:2.2em;border-bottom:2px solid var(--line);padding-bottom:4px}}
.lead{{background:#fff4e5;border:1px solid #f0c89a;border-radius:10px;padding:16px 20px;margin:16px 0}}
.lead .pt{{font:600 1.25em/1.5 Georgia,serif;letter-spacing:.02em}}
.dim{{color:var(--dim);font-weight:normal;font-size:.9em}}
code{{background:#f1efe9;padding:1px 4px;border-radius:4px}}
.t{{border-collapse:collapse;margin:8px 0;font-size:.93em}} .t td,.t th{{border:1px solid var(--line);padding:4px 8px;vertical-align:top}}
.t th{{background:#f3f1ec;text-align:left}}
.toc{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 18px}} .toc li{{margin:2px 0}}
.fig{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 14px;margin:12px 0}}
.fig h3{{margin:.3em 0}} .figrow{{display:flex;gap:16px;flex-wrap:wrap;align-items:flex-start}} .figrow img{{width:260px;border-radius:6px}}
#viz{{position:relative}} #viz svg{{width:100%;height:auto;border-radius:8px;background:#eee}}
.lab circle{{fill:rgba(255,255,255,.85);stroke:var(--acc);stroke-width:2;cursor:pointer}}
.lab text{{fill:var(--acc);font:700 15px system-ui;text-anchor:middle;dominant-baseline:central;pointer-events:none}}
.lab.sel circle{{fill:#ffe08a}} .hide .lab{{display:none}}
#info{{min-height:3.2em;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin-top:8px}}
svg.gl{{width:72px;height:72px}} td.big{{font:700 1.4em Georgia,serif;text-align:center}}
tr.c-tentative td{{background:#fffbe8}} tr.c-none td{{background:#f6f6f6;color:#888}}
.btn{{border:1px solid #aaa;background:#fff;border-radius:6px;padding:4px 10px;margin:2px;cursor:pointer;font:inherit}}
.btn:hover{{background:#f3f1ec}} textarea,input[type=text]{{font:inherit;padding:6px;border:1px solid #bbb;border-radius:6px}}
#encOut svg{{background:#fff;border:1px solid var(--line);border-radius:8px;margin:4px}}
.note{{background:#eef4fb;border-left:4px solid #6b9bd1;padding:8px 12px;border-radius:4px}}
.warn{{background:#fdf0ef;border-left:4px solid #d77;padding:8px 12px;border-radius:4px}}
</style></head><body><main>

<p class="dim"><a href="../">misc-crypto-mysteries</a> / pippinpaddleopsicus-semicircle-script</p>
<h1>Semicircle word-figures</h1>
<p class="dim">r/codes post <a href="https://www.reddit.com/r/codes/comments/1b4bm00/first_post_here_hope_this_one_is_hard_to_crack/">1b4bm00</a>,
"First post here, hope this one is hard to crack (English, hints in comments)", by u/pippinpaddleopsicus, {E(utc(post['created_utc']))}</p>

<div class="lead">
<b>Solved.</b> The page reads:
<div class="pt">GOOD JOB, REDDIT USER. SPHINX OF BLACK QUARTZ, JUDGE MY VOW. HAVE A NICE DAY. SESQUIPEDALIANISM.</div>
<p style="margin:.6em 0 0">Each drawing is one word and each <b>semicircle</b> is one letter, marked with dots, small circles
and spokes. <b>u/nants00</b> solved the first 15 words in the thread the day after posting (the middle sentence is the
pangram "Sphinx of black quartz, judge my vow"), and the author confirmed it. The big rosette at the bottom is the word
the author's hint names, <i>sesquipedalianism</i>. In this report I checked its first four semicircles: they read S-E-S-Q,
using glyphs from the solved lines. I also give the full glyph table, the reading order, the author's two dropped letters,
and an encoder/decoder.</p>
</div>

<nav class="toc"><b>Contents</b><ol>
<li><a href="#puzzle">The puzzle and the author's hints</a></li>
<li><a href="#viz-sec">Interactive overlay: every semicircle labelled</a></li>
<li><a href="#how">How the script works</a></li>
<li><a href="#glyphs">Glyph table (A–Z)</a></li>
<li><a href="#figures">Figure-by-figure transcription</a></li>
<li><a href="#last">The last word: SESQUIPEDALIANISM</a></li>
<li><a href="#slips">The author's slips (BLACK, JUDGE, V = Y)</a></li>
<li><a href="#roman">A pattern in the marks: Roman numerals?</a></li>
<li><a href="#tools">Encoder and decoder</a></li>
<li><a href="#thread">The Reddit thread</a></li>
<li><a href="#files">Files and sources</a></li>
</ol></nav>

<h2 id="puzzle">1. The puzzle and the author's hints</h2>
<p>One photo of graph paper with 16 ink figures in four rows, separated by a comma, full stops and spacing
(<a href="https://i.redd.it/gv4u4wu3otlc1.jpeg">i.redd.it/gv4u4wu3otlc1.jpeg</a>, 2822×2328, still online; a copy is in
<code>src/</code>). The post body is <code>V sbyybjrq gur ehyrf</code>, which is ROT13 for "I followed the rules", the
phrase r/codes asks posters to include. The author's hint comment (<a href="https://www.reddit.com/r/codes/comments/1b4bm00/comment/ksxuqn2/">ksxuqn2</a>):</p>
<blockquote>Each figure is a word, and every semicircle is a separate letter. First three words is "good job reddit…".
The grammar and syntax is the exact same as English. The last word is also sesquipedalianism for anyone wondering</blockquote>
<p>In a later reply the author added that "the semicircle and figure ideas are loosely inspired off of gallifreyan"
(Sherman's Circular Gallifreyan, from r/gallifreyan).</p>
<p><img src="img/photo.jpg" alt="the original photo" style="width:100%;border-radius:8px"></p>

<h2 id="viz-sec">2. Interactive overlay</h2>
<p>Each label sits inside its semicircle. Click one to see its marks and where it falls in the reading order.
Labels such as <b>N/X</b> or <b>T/Z</b> are outer loops where I could not tell which of the two letters is which.</p>
<p><button class="btn" id="tog">hide / show letters</button></p>
<div id="viz"></div>
<div id="info">Click a letter.</div>

<h2 id="how">3. How the script works</h2>
<div class="figrow">
<svg id="orderDiag" viewBox="-170 -170 340 340" style="width:300px;background:#fff;border:1px solid #ddd;border-radius:8px"></svg>
<div style="flex:1;min-width:300px">
<ul>
<li><b>One figure = one word.</b> Punctuation is ordinary ink: the comma after JOB and QUARTZ and the full stops at line ends.</li>
<li><b>Frame.</b> Every figure is built on a straight line at 45°. Circles are strung along it, each centred on the line,
so the line is a diameter and cuts every circle into two <b>semicircles</b>. Each semicircle is one letter. A 1-letter word
is a single semicircle (the word "A"); 2 letters = two semicircles on the same side (MY, OF); 3 = one circle plus one
semicircle (JOB, VOW, DAY); 4 = two full circles (GOOD, USER, HAVE, NICE).</li>
<li><b>Reading order</b> (numbered in the diagram) traces a figure eight from the top end of the line:
① upper circle, lower-right half → ② lower circle, lower-right half → ③ lower circle, upper-left half →
④ upper circle, upper-left half. u/nants00 found the direction from the double O of GOOD, which sits in ② and ③.</li>
<li><b>Longer words</b> (REDDIT, SPHINX, QUARTZ and the last word) start with the same four semicircles. Letters 5 onward
are drawn as extra loops hung off the frame. In REDDIT the 5th letter, I, is the loop on the right and the 6th, T, is
the loop below it.</li>
<li><b>Letters</b> are told apart by the marks on the arc: <b>dot</b> <code>d</code>, small <b>open circle</b> <code>c</code>,
<b>bullseye</b> <code>b</code> (small circle with a dot), occasionally <b>double ring</b> <code>cc</code>, and a
<b>spoke</b> from the circle's centre to a mark (<code>rd</code>, <code>rc</code>, <code>rb</code>). The marks are
spaced evenly along the arc. They are always placed the same way relative to the line's lower-left end, whichever side of
the line the semicircle is on. The two O's in GOOD, on opposite sides of the line, are mirror images: bullseye near the
lower-left end, dot near the centre.</li>
<li>The marks mostly matter only by kind and order. The exception is a lone dot, whose position matters:
middle = <b>E</b>, near the lower-left end = <b>Q</b>, near the upper-right end = <b>N</b>.</li>
</ul></div></div>

<h2 id="glyphs">4. Glyph table (A–Z)</h2>
<p>Marks run from the lower-left end of the semicircle's diameter to the upper-right end. Each glyph is drawn here on a
lower-right semicircle, with the diameter's lower-left end at the left. The confidence column says how well the photo
supports each glyph: <i>clear</i> = two or more matching copies; <i>single</i> = one clean copy; <i>tentative</i> = seen
only in a crowded multi-loop figure. L never appears in the solved lines (see <a href="#slips">slips</a>) and Z sits on
a loop of QUARTZ I could not separate, so neither is filled in. The last column is the Roman-numeral value from <a href="#roman">§8</a>.</p>
<table class="t" id="gtab"><tr><th>letter</th><th>glyph</th><th>marks</th><th>confidence</th><th>seen in</th><th>§8 value</th></tr>
{glyph_rows}
</table>
<p>Copyable key, marks lower-left → upper-right:<br><code style="white-space:pre-wrap">{E('  '.join(f"{L}={' '.join(t for t, p in data.GLYPHS[L][0]) or '?'}" + ({'E': '(mid)', 'N': '(UR end)', 'Q': '(LL end)'}.get(L, '')) for L in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'))}</code></p>

<h2 id="figures">5. Figure-by-figure transcription</h2>
<p>The numbers give the reading order. "Where" names the semicircle using the frame from §3.</p>
{fig_html}

<h2 id="last">6. The last word: SESQUIPEDALIANISM</h2>
<p>The author's hint says the last word "is also sesquipedalianism": it is the word, and also an example of what the word
means. u/nants00's solution stops at "Have a nice day", since the author had already given the last word. To check it,
I read the rosette's four main semicircles in the order from §3, using glyphs taken from the other lines:</p>
<table class="t"><tr><th>order</th><th>semicircle</th><th>marks</th><th>reads as</th><th>same glyph as</th></tr>
<tr><td>1</td><td>upper circle, lower-right half</td><td><code>c rd c</code></td><td><b>S</b></td><td>S in USER and SPHINX</td></tr>
<tr><td>2</td><td>lower circle, lower-right half</td><td><code>d</code> (middle)</td><td><b>E</b></td><td>E in HAVE, NICE, USER</td></tr>
<tr><td>3</td><td>lower circle, upper-left half</td><td><code>c rd c</code></td><td><b>S</b></td><td>S again</td></tr>
<tr><td>4</td><td>upper circle, upper-left half</td><td><code>d</code> (near lower-left end)</td><td><b>Q</b></td><td>Q in QUARTZ</td></tr>
</table>
<p>S-E-S-Q fits <i>sesquipedalianism</i>. The other 13 letters (U I P E D A L I A N I S M) sit on more than a dozen
overlapping outer loops. I did not trace them one by one; the ink crossings are too dense to assign every mark to a loop
with confidence. So the rest of the word rests on the author's hint and on the four semicircles above, not on a full
trace. The loops do carry the right kinds of marks: for example there are several spoke-to-open-circle loops, which the
three I's (<code>rc</code>) would need.</p>

<h2 id="slips">7. The author's slips</h2>
<ul>
<li><b>BLACK</b> has only four semicircles: B (<code>rd</code>), A, C, K (<code>c rd</code>). There is none for <b>L</b>.
u/nants00 flagged "black" as a probable mistake "based on letter counts".</li>
<li><b>JUDGE</b> has only four semicircles: J, U, a third one drawn <code>rd</code>, and E. The <code>rd</code> glyph is
B; D is <code>d rd</code> everywhere else. So either D lost its dot and G was left out, or the letters were merged. This
is the other word u/nants00 flagged.</li>
<li><b>V and Y</b> both appear as a spoke to a bullseye in the middle of the arc (<code>rb</code>): V in VOW and HAVE, Y
in MY and DAY. I found no difference between them in the photo, so the reader has to tell them apart from context.</li>
<li>In <b>OF</b> the dot of the O is drawn as a large blob. It is still the O glyph (<code>b d</code>).</li>
</ul>

<h2 id="roman">8. A pattern in the marks: Roman numerals?</h2>
<p>This is my own observation, not something the author said. Read the marks from the <i>upper-right</i> end and count
dot = I, open circle = V, bullseye = X. The ten letters without a spoke then give exactly the Roman numerals
I to X, each used once:</p>
<p><code>E=I(1) C=II(2) A=III(3) G=IV(4) H=V(5) J=VI(6) M=VII(7) R=VIII(8) O=IX(9) W=X(10)</code></p>
<p>Ten letters landing on ten distinct, correctly formed numerals (including VII, VIII and IX, which need the marks in
the right order) is unlikely to be chance. If a spoke adds 10, the spoked letters continue the sequence:
<code>B=11 D=12 F=13 K=14 I=15 U=17 S=19 (V I V read as 5+4) V=20 Y=20</code>. The letter order behind the numbers
(E C A G H J M R O W B D F K I … U … S V/Y) is not alphabetical, not English letter frequency, and not the letter
frequency of the message itself, so it looks like the author's own arbitrary assignment. The pattern also breaks in
places: E, Q and N are all a single dot and differ only in where the dot sits; P (<code>c rd d</code>) would be the
non-standard "IIV"; and V and Y collide. Treat it as a structure that seems to underlie most of the alphabet, not as a
proven rule.</p>
<table class="t"><tr><th>value</th><th>letter(s)</th></tr>{roman_rows}</table>

<h2 id="tools">9. Encoder and decoder</h2>
<h3>Encoder: write text in the semicircle script</h3>
<p>The encoder uses the glyph table above. Words of up to 4 letters use the author's own layout. For longer words it adds
more circles further down the same line instead of the author's outer loops, so treat that part as a simplified layout.
L and Z have no known glyph, so they are drawn as a "?" semicircle, and V/Y share one glyph.</p>
<p><input type="text" id="encIn" value="HAVE A NICE DAY" style="width:60%"> <button class="btn" id="encGo">draw</button></p>
<div id="encOut"></div>
<h3>Decoder: look up a semicircle</h3>
<p>Click the marks as they appear from the lower-left end of the diameter. For a lone dot, use the position buttons.</p>
<p><button class="btn mk" data-m="d">dot d</button><button class="btn mk" data-m="c">open circle c</button>
<button class="btn mk" data-m="b">bullseye b</button><button class="btn mk" data-m="cc">double ring cc</button>
<button class="btn mk" data-m="rd">spoke→dot rd</button><button class="btn mk" data-m="rc">spoke→circle rc</button>
<button class="btn mk" data-m="rb">spoke→bullseye rb</button> <button class="btn" id="decClr">clear</button><br>
lone dot: <button class="btn pos" data-p="0.25">near lower-left end</button><button class="btn pos" data-p="0.5">middle</button>
<button class="btn pos" data-p="0.84">near upper-right end</button></p>
<p>Marks: <code id="decSeq">(none)</code> → <b id="decOut">—</b></p>

<h2 id="thread">10. The Reddit thread</h2>
<p>All 17 comments, retrieved through the Arctic Shift archive; reddit.com refuses scripts. Two comments are
<code>[removed]</code> in every archive, and PullPush timed out.</p>
<table class="t"><tr><th>time</th><th>user</th><th>id</th><th>text</th></tr>
{comment_rows}
</table>
<p><b>Credits:</b> u/pippinpaddleopsicus (author, hints); <b>u/nants00</b> (solution of the first 15 words, comment
<a href="https://www.reddit.com/r/codes/comments/1b4bm00/comment/kt0fnq8/">kt0fnq8</a>, method in
<a href="https://www.reddit.com/r/codes/comments/1b4bm00/comment/kt0ge5f/">kt0ge5f</a>: "identifying letter counts based
on short words (a, my, vow) and using 'good' to know which direction to read"); u/randomcookiename (likened it to the game
Sprouts), u/hardyhrdhead (four-colour-theorem net), u/SnowyPear (spotted the Gallifreyan inspiration), u/Snarfleez,
u/mmmUrsulaMinor.</p>

<h2 id="files">11. Files and sources</h2>
<ul>
<li><code>src/original_gv4u4wu3otlc1.jpeg</code>: the original photo; <code>src/post_arcticshift.json</code>,
<code>src/comments_arcticshift.json</code>: post and comments from
<a href="https://arctic-shift.photon-reddit.com/api/posts/ids?ids=1b4bm00">Arctic Shift</a>.</li>
<li><code>results/plaintext.txt</code>, <code>results/transcription.json</code> (every semicircle, its slot, marks and
letter), <code>results/glyph_table.json</code>, <code>results/geometry.json</code> (overlay coordinates).</li>
<li><code>work/data.py</code> (transcription and glyph data), <code>work/make_images.py</code>, <code>work/build_report.py</code>.</li>
<li>Post: <a href="https://www.reddit.com/r/codes/comments/1b4bm00/first_post_here_hope_this_one_is_hard_to_crack/">reddit.com/r/codes/comments/1b4bm00</a>
(2 March 2024, flair "Unsolved", author's <code>[solved]</code> comment
<a href="https://www.reddit.com/r/codes/comments/1b4bm00/comment/kt1jvyg/">kt1jvyg</a>).</li>
</ul>
<p class="dim">Report built {datetime.date.today().isoformat()}.</p>
</main>
<script>
const D = {JS_DATA};
const G = D.glyphs;
// ---------- glyph drawing ----------
const NS='http://www.w3.org/2000/svg';
function el(tag,attrs,parent){{const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e;}}
// semicircle on diameter P(lower-left)->Q(upper-right); side 'LR' or 'UL'
function drawSemi(g,P,Q,side,marks,opt){{
  opt=opt||{{}};
  const cx=(P[0]+Q[0])/2, cy=(P[1]+Q[1])/2, r=Math.hypot(Q[0]-P[0],Q[1]-P[1])/2;
  const a0=Math.atan2(P[1]-cy,P[0]-cx);
  const sgn = side==='LR' ? -1 : 1;     // LR: angle decreases from P to Q (through lower-right)
  const pt=t=>{{const a=a0+sgn*Math.PI*t;return [cx+r*Math.cos(a),cy+r*Math.sin(a)];}};
  let d='M'+P[0]+' '+P[1];
  for(let i=1;i<=40;i++){{const p=pt(i/40);d+=' L'+p[0].toFixed(2)+' '+p[1].toFixed(2);}}
  el('path',{{d:d,fill:'none',stroke:'#222','stroke-width':opt.w||2.2}},g);
  const ms=r*0.11;
  if(!marks){{const p=pt(0.5);const t=el('text',{{x:p[0],y:p[1],'font-size':r*0.35,'text-anchor':'middle','dominant-baseline':'central',fill:'#b3261e'}},g);t.textContent='?';return;}}
  for(const [type,pos] of marks){{
    const p=pt(pos);
    if(type[0]==='r') el('line',{{x1:cx,y1:cy,x2:p[0],y2:p[1],stroke:'#222','stroke-width':(opt.w||2.2)*0.8}},g);
    const k=type.replace(/^r/,'');
    if(k==='d') el('circle',{{cx:p[0],cy:p[1],r:ms*0.75,fill:'#222'}},g);
    if(k==='c'||k==='b'||k==='cc') el('circle',{{cx:p[0],cy:p[1],r:ms*1.15,fill:'#fff',stroke:'#222','stroke-width':(opt.w||2.2)*0.8}},g);
    if(k==='cc') el('circle',{{cx:p[0],cy:p[1],r:ms*0.6,fill:'none',stroke:'#222','stroke-width':(opt.w||2.2)*0.7}},g);
    if(k==='b') el('circle',{{cx:p[0],cy:p[1],r:ms*0.45,fill:'#222'}},g);
  }}
}}
// glyph table cells
document.querySelectorAll('svg.gl').forEach(s=>{{
  const L=s.dataset.letter, gl=G[L];
  el('line',{{x1:-42,y1:42,x2:42,y2:-42,stroke:'#999','stroke-width':1.5}},s);
  drawSemi(s,[-42,42],[42,-42],'LR',gl.marks.length?gl.marks:null);
}});
// ---------- reading-order diagram ----------
(function(){{
  const s=document.getElementById('orderDiag'); const R=70;
  const LL=[-140,140], J=[0,0], T=[140,-140];
  el('line',{{x1:LL[0]*1.02,y1:LL[1]*1.02,x2:T[0]*1.02,y2:T[1]*1.02,stroke:'#222','stroke-width':2}},s);
  const parts=[[J,T,'LR','1'],[LL,J,'LR','2'],[LL,J,'UL','3'],[J,T,'UL','4']];
  for(const [P,Q,side,n] of parts){{
    const g=el('g',{{}},s); drawSemi(g,P,Q,side,[]);
    const cx=(P[0]+Q[0])/2, cy=(P[1]+Q[1])/2; const k=side==='LR'?1:-1;
    const t=el('text',{{x:cx+k*38,y:cy+k*38,'font-size':26,'font-weight':700,fill:'#b3261e','text-anchor':'middle','dominant-baseline':'central'}},s); t.textContent=n;
  }}
  const t=el('text',{{x:150,y:-150,'font-size':13,'text-anchor':'end',fill:'#555'}},s); t.textContent='start: top end';
}})();
// ---------- overlay ----------
(function(){{
  const W=D.geom.web_size[0],H=D.geom.web_size[1];
  const s=el('svg',{{viewBox:'0 0 '+W+' '+H}},document.getElementById('viz'));
  el('image',{{href:'img/photo.jpg',x:0,y:0,width:W,height:H}},s);
  const info=document.getElementById('info');
  for(const f of D.geom.figures){{
    let n=0;
    for(const L of f.labels){{
      n++;
      const g=el('g',{{class:'lab'}},s);
      const txt=L.letter.length>3?'…':L.letter;
      el('circle',{{cx:L.x,cy:L.y,r:txt.length>1?17:13}},g);
      const t=el('text',{{x:L.x,y:L.y}},g); t.textContent=txt;
      g.addEventListener('click',()=>{{
        s.querySelectorAll('.lab').forEach(x=>x.classList.remove('sel')); g.classList.add('sel');
        const slot={{'UR-LR':'① upper circle, lower-right half','LL-LR':'② lower circle, lower-right half','LL-UL':'③ lower circle, upper-left half','UR-UL':'④ upper circle, upper-left half','loop':'outer loop (letter 5+)'}}[L.slot];
        info.innerHTML='<b>'+f.word+'</b>: letter <b>'+L.letter+'</b>, '+slot+(L.marks?'; marks <code>'+L.marks+'</code>':'')+(L.note?' ('+L.note+')':'')+
          ' <a href="#fig-'+f.key+'">figure table</a>';
      }});
    }}
  }}
  document.getElementById('tog').onclick=()=>document.getElementById('viz').classList.toggle('hide');
}})();
// ---------- encoder ----------
function glyphFor(ch){{ch=ch.toUpperCase(); if(!G[ch])return undefined; return G[ch].marks.length?G[ch].marks:null;}}
function drawWord(word){{
  const letters=[...word.toUpperCase()].filter(c=>/[A-Z]/.test(c));
  const n=letters.length; if(!n)return null;
  const R=40, step=2*R/Math.SQRT2;          // circle diameter along the 45° line
  const nCirc=Math.max(2,Math.ceil(n/2));
  // circle k (0=upper) spans from node k+1 (lower-left) to node k (upper-right)
  const node=k=>[ -k*step, k*step ];
  const pad=R+14, minx=node(nCirc)[0]-pad, maxx=pad, miny=-pad, maxy=node(nCirc)[1]+pad;
  const s=el('svg',{{viewBox:[minx,miny,maxx-minx,maxy-miny].join(' '),width:(maxx-minx)*0.9,height:(maxy-miny)*0.9}});
  // slots: upper-LR, lower-LR, lower-UL, upper-UL, then circles 2.. (LR then UL)
  const slots=[[0,'LR'],[1,'LR'],[1,'UL'],[0,'UL']];
  for(let k=2;k<nCirc;k++){{slots.push([k,'LR']);slots.push([k,'UL']);}}
  let lastCirc=0;
  letters.forEach((L,i)=>{{const [k]=slots[i]; lastCirc=Math.max(lastCirc,k);}});
  const lineEnd = n===1 ? node(2) : node(lastCirc+1);
  el('line',{{x1:node(0)[0],y1:node(0)[1],x2:lineEnd[0],y2:lineEnd[1],stroke:'#222','stroke-width':2.2}},s);
  letters.forEach((L,i)=>{{
    const [k,side]=slots[i]; const P=node(k+1), Q=node(k);
    const g=el('g',{{}},s); drawSemi(g,P,Q,side,glyphFor(L));
  }});
  const t=el('text',{{x:minx+6,y:maxy-6,'font-size':12,fill:'#777'}},s); t.textContent=word.toUpperCase();
  return s;
}}
function encode(){{
  const out=document.getElementById('encOut'); out.innerHTML='';
  for(const w of document.getElementById('encIn').value.split(/\\s+/)){{const s=drawWord(w); if(s)out.appendChild(s);}}
}}
document.getElementById('encGo').onclick=encode; document.getElementById('encIn').addEventListener('keydown',e=>{{if(e.key==='Enter')encode();}});
encode();
// ---------- decoder ----------
let seq=[]; let lonePos=null;
function decode(){{
  document.getElementById('decSeq').textContent=seq.length?seq.join(' ')+(lonePos!==null&&seq.length===1&&seq[0]==='d'?' @'+lonePos:''):'(none)';
  const hits=[];
  for(const [L,g] of Object.entries(G)){{
    const types=g.marks.map(m=>m[0]);
    if(types.length!==seq.length||!types.every((t,i)=>t===seq[i]))continue;
    if(seq.length===1&&seq[0]==='d'&&lonePos!==null&&Math.abs(g.marks[0][1]-lonePos)>0.2)continue;
    hits.push(L+(g.conf==='tentative'?' (tentative)':''));
  }}
  document.getElementById('decOut').textContent=seq.length?(hits.join(' or ')||'no letter in the table'):'—';
}}
document.querySelectorAll('.mk').forEach(b=>b.onclick=()=>{{seq.push(b.dataset.m);decode();}});
document.querySelectorAll('.pos').forEach(b=>b.onclick=()=>{{seq=['d'];lonePos=parseFloat(b.dataset.p);decode();}});
document.getElementById('decClr').onclick=()=>{{seq=[];lonePos=null;decode();}};
</script>
</body></html>
"""
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('index.html', len(page))
