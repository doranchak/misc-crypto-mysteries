# Build index.html from results/transcription.json + work/key.py
import sys, os, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from key import KEY, ORDER, NOT_ATTESTED
T = json.load(open('results/transcription.json'))
THREAD = json.load(open('src/reddit/thread.json'))
E = html.escape
CONF = {'h': ('clear', 'good'), 'm': ('probable', 'warn'), 'l': ('position only', 'bad')}

def svg(d, w=46, extra=''):
    return f'<svg class="gsvg" viewBox="0 0 100 130" width="{w}" height="{round(w*1.3)}" {extra}><path d="{d}"/></svg>'

# ---- per-letter instances
inst = {}
for li, L in enumerate(T['lines']):
    for wi, w in enumerate(L):
        for k, l in enumerate(w['letters']):
            inst.setdefault(l['letter'], []).append((li, wi, k, w['word'], l))

def key_rows():
    rows = []
    for ch in ORDER:
        if ch not in KEY:
            continue
        k = KEY[ch]; ins = inst.get(ch, [])
        lab, cls = CONF[k['conf']]
        imgs = ''.join(f'<img src="{l["crop"]}" class="c-{l["conf"]}" title="{E(word)} (letter {kk+1}): {CONF[l["conf"]][0]}" alt="{ch} in {E(word)}">' for (li, wi, kk, word, l) in ins)
        cnt = {c: sum(1 for x in ins if x[4]['conf'] == c) for c in 'hml'}
        rows.append(f'<tr id="key-{E(ch)}"><td class="L">{E(ch)}</td><td class="gs">{svg(k["svg"])}</td><td><b>{E(k["name"])}</b><br><span class="small">{E(k["desc"])}</span></td>'
                    f'<td><span class="pill {cls}">{lab}</span></td><td class="n">{len(ins)}</td><td class="n small">{cnt["h"]}/{cnt["m"]}/{cnt["l"]}</td><td class="ex">{imgs}</td></tr>')
    return '\n'.join(rows)

def reverse_rows():
    rev = sorted(((k['name'], ch, k['conf']) for ch, k in KEY.items()), key=lambda x: (x[0].startswith('('), x[0].lower()))
    return '\n'.join(f'<tr><td class="gs">{svg(KEY[ch]["svg"], 34)}</td><td>{E(name)}</td><td class="L">{E(ch)}</td><td><span class="pill {CONF[c][1]}">{CONF[c][0]}</span></td></tr>' for name, ch, c in rev)

def transcription_html():
    out = []
    for li, L in enumerate(T['lines']):
        out.append(f'<div class="tline"><div class="ln">line {li+1}</div>')
        for wi, w in enumerate(L):
            lets = ''.join(f'<figure class="lt"><img src="{l["crop"]}" class="c-{l["conf"]}" alt=""><figcaption class="c-{l["conf"]}">{E(l["letter"])}</figcaption></figure>' for l in w['letters'])
            out.append(f'<div class="tword"><img class="wimg" src="{w["crop"]}" alt="{E(w["word"])}"><div class="wl">{lets}</div><div class="wt">{E(w["word"])}</div></div>')
        out.append('</div>')
    return '\n'.join(out)

def comments_html():
    rows = []
    for c in THREAD['comments']:
        if c['author'] == 'AutoModerator':
            continue
        body = E(c['body']).replace('\n', '<br>')
        rows.append(f'<tr><td><a href="https://www.reddit.com/user/{E(c["author"])}/">u/{E(c["author"])}</a>{" (OP)" if c["author"]=="magicbeaans" else ""}</td><td class="small mono">{E(c["created"][:10])}</td><td class="n">{E(c["score"] or "")}</td><td class="small">{body} <a href="{E(c["permalink"])}">link</a></td></tr>')
    return '\n'.join(rows)

DATA = {'lines': [[{'word': w['word'], 'box': w['box'], 'letters': [{'c': l['letter'], 'b': l['box'], 'f': l['conf'], 'img': l['crop']} for l in w['letters']]} for w in L] for L in T['lines']],
        'size': T['size'], 'key': {ch: {'svg': k['svg'], 'name': k['name'], 'conf': k['conf']} for ch, k in KEY.items()}, 'na': NOT_ATTESTED}

n_letters = sum(len(v) for v in inst.values())
n_h = sum(1 for v in inst.values() for x in v if x[4]['conf'] == 'h')
n_m = sum(1 for v in inst.values() for x in v if x[4]['conf'] == 'm')
n_l = n_letters - n_h - n_m

PAGE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>"Fancy looking code": Arya's childhood writing system, a Polish note in overlapping invented letters</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#6b3fa0;--blue:#2a6f97;
 --good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde8e6;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1160px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:21px;margin:0 0 8px} h3{font-size:16px;margin:18px 0 6px}
section{margin-top:40px}
a{color:var(--blue)}
.sub{color:var(--muted);font-size:14px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code,.mono{font-family:var(--mono);font-size:13px} code{background:var(--soft);padding:1px 5px;border-radius:4px}
.answer{display:grid;grid-template-columns:1fr 1fr;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fffef9;margin-top:16px}
@media (max-width:760px){.answer{grid-template-columns:1fr}}
.answer>div{padding:14px 20px;font:500 18px/1.6 Georgia,"Times New Roman",serif}
.answer .en{border-left:1px dashed #e5d9c3;color:#1d2b8f}
.answer .hd{display:block;font:600 11px/1.2 -apple-system,Segoe UI,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8a8f98;margin-bottom:6px}
nav.toc{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin-top:22px}
nav.toc ol{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}
@media (max-width:700px){nav.toc ol{columns:1}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}
.twocol{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start} @media (max-width:820px){.twocol{grid-template-columns:1fr}}
figure{margin:0} figure img{max-width:100%;border:1px solid var(--line);border-radius:6px} figcaption{font-size:13px;color:var(--muted)}
table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}
th,td{padding:5px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
td.L{font:700 22px var(--mono);color:var(--accent);width:44px;text-align:center}
td.gs{width:56px} td.n{text-align:right;font-variant-numeric:tabular-nums;width:44px}
td.ex img{height:52px;width:auto;margin:1px;border-radius:3px;vertical-align:middle;border:2px solid #ccc}
.gsvg path{fill:none;stroke:#2b2b2b;stroke-width:6;stroke-linecap:round;stroke-linejoin:round}
.pill{display:inline-block;border-radius:10px;padding:1px 8px;font-size:12px;font-weight:600;white-space:nowrap}
.pill.good{background:var(--good-soft);color:var(--good)} .pill.warn{background:var(--warn-soft);color:var(--warn)} .pill.bad{background:var(--bad-soft);color:var(--bad)}
img.c-h,.lt img.c-h{border-color:#2f9e5a!important} img.c-m{border-color:#e0a020!important} img.c-l{border-color:#d0453a!important}
figcaption.c-h{color:var(--good)} figcaption.c-m{color:var(--warn)} figcaption.c-l{color:var(--bad)}
.tline{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:flex-start;padding:10px 0;border-bottom:1px solid var(--line)}
.tline .ln{width:44px;color:var(--muted);font-size:12px;padding-top:30px}
.tword{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:5px;max-width:330px}
.tword .wimg{height:84px;width:auto;display:block;border:0}
.tword .wl{display:flex;flex-wrap:wrap;gap:3px;margin-top:4px}
.lt img{height:40px;width:auto;border:2px solid #ccc;border-radius:3px;display:block}
.lt figcaption{text-align:center;font:700 13px var(--mono)}
.tword .wt{font:700 14px var(--mono);letter-spacing:.08em;color:var(--accent);margin-top:2px}
/* visualizer */
#viz{position:relative;width:100%;max-width:1120px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#eee}
#viz img{display:block;width:100%;border:0;border-radius:0}
#viz .bx{position:absolute;border:2px solid transparent;border-radius:3px;cursor:pointer}
#viz .bx.w{border-color:rgba(42,111,151,.35)}
#viz.showall .bx.l.h{border-color:rgba(47,158,90,.85)} #viz.showall .bx.l.m{border-color:rgba(224,160,32,.9)} #viz.showall .bx.l.l{border-color:rgba(208,69,58,.85)}
#viz .bx.l.on{border-color:#6b3fa0!important;background:rgba(107,63,160,.18);z-index:5}
#viz .bx.w.on{border-color:#2a6f97;background:rgba(42,111,151,.10)}
#viz .tag{position:absolute;font:700 13px var(--mono);color:#fff;background:#6b3fa0;padding:0 4px;border-radius:3px;pointer-events:none;transform:translate(-50%,-115%);z-index:6}
.plines{margin-top:10px}
.pline{font:700 21px/1.9 var(--mono);letter-spacing:.06em;word-spacing:.35em}
.pline .ch{cursor:pointer;border-bottom:3px solid transparent;padding:0 1px}
.pline .ch.h{border-bottom-color:#9fd8b4} .pline .ch.m{border-bottom-color:#f0d08a} .pline .ch.l{border-bottom-color:#f2a8a0}
.pline .ch.on{background:#6b3fa0;color:#fff;border-radius:3px}
.pline .wd{white-space:nowrap}
#vinfo{min-height:66px;display:flex;gap:12px;align-items:center;margin-top:6px}
#vinfo img{height:62px;border:2px solid #ccc;border-radius:4px}
.legend span{display:inline-block;margin-right:12px;font-size:13px}
.legend i{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:4px;vertical-align:-1px}
/* encoder */
textarea{width:100%;font:16px var(--mono);padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}
#encout{background:#fffdf6;border:1px solid var(--line);border-radius:6px;padding:10px;min-height:120px;overflow-x:auto}
#encout svg path{fill:none;stroke:#333;stroke-width:5;stroke-linecap:round;stroke-linejoin:round}
#encout svg .ph{stroke:#bbb;stroke-dasharray:6 5;stroke-width:3}
#encout svg text{font:600 34px var(--mono);fill:#aaa}
.pal{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.pal button{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:2px 4px;cursor:pointer;display:flex;flex-direction:column;align-items:center;font:11px var(--mono);color:var(--muted)}
.pal button:hover{border-color:var(--accent)}
#decout{font:700 20px var(--mono);letter-spacing:.08em;min-height:32px;padding:6px 10px;background:var(--panel);border:1px solid var(--line);border-radius:6px;margin-top:8px}
label{font-size:14px;margin-right:14px}
</style>
</head>
<body>
<header>
<h1>"Fancy looking code": a Polish note in Arya's childhood writing system</h1>
<div class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/1pqeemm/fancy_looking_code/">1pqeemm</a> by u/magicbeaans, 19 Dec 2025, showing a Threads post by <a href="https://www.threads.com/@aryasilvart/post/DSaeBhijVRs">@aryasilvart</a> (18 Dec 2025). Report written 26 Dec 2026.</div>
<div class="status">SOLVED. The reading posted by u/YefimShifrin is confirmed: every word, the punctuation and the repeated letters fit one consistent invented alphabet.</div>

<div class="answer">
<div><span class="hd">Plaintext (Polish, with one English phrase)</span>Jest jeszcze dość wcześnie, ale zebra ma paski.<br>Jestem w chuj zmęczona, I like pancakes, placki.<br>Gdyby babcia miała koła, to by była rowerem.</div>
<div class="en"><span class="hd">English</span>It's still fairly early, but the zebra has stripes.<br>I'm fucking exhausted. I like pancakes, <i>placki</i> [= pancakes].<br>If grandma had wheels, she'd be a bicycle.</div>
</div>
<p><b>Method in one line:</b> this is a home-made alphabet: one invented glyph per Latin/Polish letter (A = V, B = 8, E = small raised loop, I = x, K = small oval, M = ʒ, O = ɯ, S = a tall stroke, W = π, Y = y and so on). Each word is written as a single tangle in which the letters overlap. It is not a code or a cipher: the words are ordinary Polish and need no key beyond the letter shapes.</p>
<p class="small muted">The writer, Arya (@aryasilvart), says she made the script up at the age of 11 after someone read her diary. In a follow-up post she named it "George", because a Georgian friend said it looked a little like Georgian letters. The three sentences are a sample in the script, not a secret: an opening non sequitur, a vulgar "I'm exhausted", a pancake line and a well-known Polish proverb.</p>

<nav class="toc"><b>Contents</b><ol>
<li><a href="#images">The images</a></li>
<li><a href="#translation">Translation and notes</a></li>
<li><a href="#system">How the writing system works</a></li>
<li><a href="#key">Key table (letter → glyph)</a></li>
<li><a href="#reverse">Reverse key (glyph → letter)</a></li>
<li><a href="#check">Glyph-by-glyph check of the proposed reading</a></li>
<li><a href="#zmeczona">ZMĘCZONA or ZMĘCZONY?</a></li>
<li><a href="#transcription">Transcription (every word, every letter)</a></li>
<li><a href="#viz-sec">Interlinear visualizer</a></li>
<li><a href="#encoder">Encoder / decoder</a></li>
<li><a href="#how">How it was found</a></li>
<li><a href="#sources">Sources and credits</a></li>
<li><a href="#open">Open questions</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>
</header>
<main>

<section id="images">
<h2>1. The images</h2>
<p>The Reddit post only had a 1290×1203 phone screenshot of the Threads post. The Threads page still serves the original photo at <b>3252×1829</b>, 2.5 times the screenshot's resolution, and all glyph work below was done on that photo. The two annotated images are u/YefimShifrin's comment attachments: a first partial labelling, then the full reading.</p>
<figure><img src="img/note_1600.jpg" alt="Pencil note in an invented script, three lines"><figcaption>Original photo from the Threads post <a href="https://www.threads.com/@aryasilvart/post/DSaeBhijVRs">DSaeBhijVRs</a> (full size in <code>src/threads/DSaeBhijVRs_note_3252x1829.webp</code>).</figcaption></figure>
<div class="twocol" style="margin-top:14px">
<figure><img src="src/reddit/t27t6e6tx38g1.jpg" alt="Screenshot of the Threads post as posted on Reddit"><figcaption>The image posted to r/codes (screenshot of the Threads post).</figcaption></figure>
<div>
<figure><img src="img/fancy-looking-code-v0-5cj36c7mox8i1.jpg" alt="First annotated version"><figcaption>u/YefimShifrin, 21 Dec 2026: first labels ("GDYBY BABCIA MIAŁA KOŁA TO BY BYŁA ROWEREM").</figcaption></figure>
<figure style="margin-top:10px"><img src="img/fancy-looking-code-v0-yu73rq2ulh9i1.jpg" alt="Second annotated version"><figcaption>u/YefimShifrin, 24 Dec 2026: full reading, made "with some help from r/learnpolish".</figcaption></figure>
</div></div>
</section>

<section id="translation">
<h2>2. Translation and notes</h2>
<table>
<tr><th>Polish</th><th>Literal</th><th>Meaning / note</th></tr>
<tr><td><b>Jest jeszcze dość wcześnie,</b></td><td>it-is still fairly early</td><td>"It's still quite early,"</td></tr>
<tr><td><b>ale zebra ma paski</b></td><td>but zebra has stripes</td><td>"but the zebra has stripes": a deliberate non sequitur stating the obvious. I know of no idiom behind it; it reads as a silly filler sentence for showing off the script.</td></tr>
<tr><td><b>Jestem w chuj zmęczona,</b></td><td>I-am in dick tired (fem.)</td><td>"I'm fucking exhausted." <i>W chuj</i> is a vulgar intensifier (literally "into a dick", meaning "extremely"). <i>Zmęczona</i> is the feminine form; a man would write <i>zmęczony</i> (see <a href="#zmeczona">§7</a>).</td></tr>
<tr><td><b>I like pancakes, placki</b></td><td>(English) + pancakes</td><td>An English phrase followed by the Polish word for it: <i>placki</i> = pancakes or fritters (e.g. <i>placki ziemniaczane</i>, potato pancakes).</td></tr>
<tr><td><b>Gdyby babcia miała koła, to by była rowerem.</b></td><td>if grandma had wheels, then she would-be a-bicycle</td><td>A Polish proverb used to brush off pointless "what if" talk, like "if ifs and buts were candy and nuts". The same joke exists in Italian and English ("if my grandmother had wheels she'd be a bike").</td></tr>
</table>
</section>

<section id="system">
<h2>3. How the writing system works</h2>
<div class="twocol">
<div>
<ul>
<li><b>Alphabetic, one glyph per letter.</b> The script spells Polish (and one English phrase) letter by letter, including the digraphs: CZ, SZ and CH are written as two letters. Commenters guessed a syllabary or abjad, but that does not fit: short words like <i>MA</i>, <i>TO</i> and <i>BY</i> show two separate glyphs, and the one-letter words <i>I</i> and <i>W</i> are single glyphs.</li>
<li><b>Word = one ligature.</b> Inside a word the letters are drawn overlapping and stacked, not side by side. The order runs roughly left to right, but a letter is often written on top of or through the previous one (J's swash crosses S; Z's bar crosses C's hook; in MIAŁA the A and Ł share a stroke). This is the "grouping characters together" that u/YefimShifrin noticed, and it is why the text looks like Chinese or Georgian at first glance. Words are separated by clear gaps.</li>
<li><b>E floats.</b> E is a small closed loop and is almost always lifted above the word (JEST, JESZCZE ×2, ZEBRA, JESTEM ×2, LIKE, ROWEREM). It is the easiest letter to spot and gives each word its "crown".</li>
<li><b>Look-alike letters.</b> Some glyphs are Latin letters that have been turned or simplified: A is an open V (an A upside down without its bar), B is an 8, Y is a y (or turned ʎ), M is a sideways 3 (ʒ), I is an x, O is ɯ (an omega-like U with a middle stroke), W is π, Z is Γ, L is an upside-down L (⅂). Others are freer inventions: K is a small oval, S a bare stroke, J a hooked swash, T a bar with a hook.</li>
<li><b>Polish diacritics are extra marks.</b> Ł always carries a <b>dot</b> (three times out of three: MIAŁA, KOŁA, BYŁA). Ś in DOŚĆ is the S stroke with an acute-like arm attached, which makes it look like a K. A detached dot follows DOŚĆ; it is probably the mark on Ć, because a full stop there would cut <i>jeszcze dość | wcześnie</i> in half. Ę in ZMĘCZONA is a small detached circle above the word. Ą, Ń, Ó, Ź and Ż do not occur.</li>
<li><b>Punctuation is Latin.</b> The commas after WCZEŚNIE, ZMĘCZONA and PANCAKES and the full stop after ROWEREM are ordinary marks, in exactly the places the proposed reading needs them.</li>
</ul>
</div>
<figure><img src="img/overlay.jpg" alt="Letter boxes over the note"><figcaption>My letter segmentation: <span style="color:#2f7d4f">green</span> = glyph clearly isolated, <span style="color:#a16207">orange</span> = probable (strokes shared with neighbours), <span style="color:#b42318">red</span> = only the position is known.</figcaption></figure>
</div>
</section>

<section id="key">
<h2>4. Key table (letter → glyph)</h2>
<p>Every letter that occurs, with my redrawing of its typical form, a description, how sure I am, and <b>every instance</b> cropped from the photo (border colour = confidence for that instance; counts are clear/probable/position-only). The redrawings are idealised from the crops, not traces. Not attested in the note: __NA__.</p>
<table>
<tr><th>Letter</th><th>Glyph</th><th>Form</th><th>Key confidence</th><th class="n">n</th><th class="n">h/m/l</th><th>Instances in the note</th></tr>
__KEYROWS__
</table>
</section>

<section id="reverse">
<h2>5. Reverse key (glyph → letter)</h2>
<div class="twocol"><table><tr><th>Glyph</th><th>Shape</th><th>Letter</th><th>Confidence</th></tr>
__REVROWS__
</table>
<div class="note"><b>Not one-to-one in my reading:</b><br>• <b>B and P</b> both look like an 8 with a waist tick. P's top loop is a little taller and narrower, but I cannot separate the two reliably; the writer probably had a distinction that pencil and speed blurred.<br>• Several letters are lambda- or V-like. <b>A</b> is a plain V. <b>Y</b> is a V with one arm running past the point. <b>N</b> is a pointed arch (Λ). <b>R</b> is a lambda with a curled top. Inside tangles these can look alike (the first R of ROWEREM is very close to the turned Y of GDYBY).<br>• <b>T</b> has two forms (a bar with a hook in TO, a б-like stem in JEST and JESTEM), and <b>L</b> has two (⅂ or an arch in PLACKI and LIKE, a tall stroke with a foot in ALE).</div>
</div>
</section>

<section id="check">
<h2>6. Glyph-by-glyph check of the proposed reading</h2>
<p>I read the glyphs independently on the full-size photo, then aligned the proposed reading letter by letter (__NL__ letters in 24 words): <b>__NH__ clear</b>, <b>__NM__ probable</b>, <b>__NLL__ position only</b>. There are no contradictions: no glyph that is clear in one place stands for a different letter somewhere else, except B and P, which look alike. The evidence, from strongest to weakest:</p>
<ol>
<li><b>Word structure.</b> The note has 8 + 8 + 8 word clusters, and the reading has 8 + 8 + 8 words. The one-glyph clusters are exactly I and W. The two-glyph clusters are MA, TO and BY.</li>
<li><b>Punctuation.</b> The commas after cluster 4 of line 1 and clusters 4 and 7 of line 2, and the full stop after the last cluster, fall where the Polish sentence needs them: "wcześnie," "zmęczona," "pancakes," "rowerem."</li>
<li><b>Repeated letters recur as the same glyph.</b> The 8 (B) is in GDYBY, BABCIA ×2, BY, BYŁA and ZEBRA. The V (A) ends MA, ZEBRA, MIAŁA, KOŁA and BYŁA and is the A of ALE. The x (I) is the word I and ends PASKI and PLACKI (KI = oval + x both times). The raised loop (E) is in every E word. The ʒ (M) is in MA, MIAŁA, JESTEM and ZMĘCZONA. JES- starts JEST, JESZCZE and JESTEM with the same swash + long stroke + loop. Every -ŁA has a dot before its final V.</li>
<li><b>Shared fragments line up.</b> BY and BYŁA begin with the same "8 y". GDYBY contains "y 8 ʎ". PASKI has "V | o x" (A S K I), and the S is the same bare stroke as at the end of PANCAKES.</li>
</ol>
<div class="note"><b>Places where I could not confirm the letter split (the word as a whole still fits):</b> CHUJ (the C, H and U run into one curl-bowl-stem tangle; only the J bar is distinct), WCZEŚNIE (the densest cluster: W, the S stroke and the two E loops are visible, the rest are not separable), the SZCZ run in JESZCZE, the CZ in ZMĘCZONA, the second half of PANCAKES (C, A, E), GD in GDYBY, and REM in ROWEREM. None of these places shows a glyph that contradicts the reading.</div>
</section>

<section id="zmeczona">
<h2>7. ZMĘCZONA or ZMĘCZONY?</h2>
<div class="twocol">
<figure><img src="__ZMCROP__" alt="ZMĘCZONA" style="max-height:260px"><figcaption>ZMĘCZONA, line 2 (the comma at the right is the sentence comma).</figcaption></figure>
<div>
<p>The last glyph is an X-like figure. Its upper half is a <b>V whose two arms meet in a point</b>, which is exactly this writer's A, and it looks like the capped A at the end of KOŁA. The strokes below the point are explained by the O (ɯ) and N drawn under it. A Y in this script is a V with <i>one</i> arm continued past the point (y in BY and BYŁA, ʎ in GDYBY). Here both lower strokes are there, and one of them is clearly the O's right side.</p>
<p><b>Verdict: ZMĘCZONA (feminine), probable but not certain.</b> It also fits the writer, whose name, Arya, is usually a woman's (nothing in her English posts marks gender either way). u/YefimShifrin's "(A/Y)" was a fair hedge. If the glyph were Y it would be the only Y in the note drawn as a full X.</p>
</div></div>
</section>

<section id="transcription">
<h2>8. Transcription</h2>
<p>There is no Unicode for this script, so the transcription is the photo itself cut into words and letters, with the Latin value under each piece. Letter crops are boxes around the strokes I assign to that letter; neighbouring strokes often show in the box because the letters overlap. The text version is the plaintext above, plus the punctuation marks , , , and . which are ordinary Latin punctuation.</p>
__TRANS__
<p class="small muted">How it was made: I zoomed into every word of the 3252 px photo (grey-level and background-normalised threshold views), traced the strokes, and aligned the proposed letters to stroke groups. Letters were cross-checked between words that share them (see §6). The boxes are in <code>work/segmentation.py</code> and <code>results/transcription.json</code>.</p>
</section>

<section id="viz-sec">
<h2>9. Interlinear visualizer</h2>
<p>Hover over (or tap) a letter in the text to see where it is on the note, or hover over the note to find the letter. <label><input type="checkbox" id="showall"> show all letter boxes</label></p>
<div class="legend"><span><i style="background:#9fd8b4"></i>clear</span><span><i style="background:#f0d08a"></i>probable</span><span><i style="background:#f2a8a0"></i>position only</span></div>
<div id="viz"><img src="img/note_1600.jpg" alt="note"></div>
<div id="vinfo"><span class="muted small">Point at a letter…</span></div>
<div class="plines" id="plines"></div>
</section>

<section id="encoder">
<h2>10. Encoder / decoder</h2>
<p>Type Polish (or English) text and it is drawn in "George", using my idealised glyphs. "Ligature mode" packs each word's letters on top of one another and lifts the E's, in the writer's style. Letters that never occur in the note (F, Q, V, X, Ą, Ń, Ó, Ź, Ż) are shown as dashed placeholders. Letters marked uncertain in the key (G, H, U, Ć, Ę, D) are guesses.</p>
<textarea id="encin" rows="2">Gdyby babcia miała koła, to by była rowerem.</textarea>
<p><label><input type="checkbox" id="lig" checked> ligature mode (overlap letters, raise E)</label><label>size <input type="range" id="sz" min="24" max="80" value="46"></label></p>
<div id="encout"></div>
<h3>Decoder: click glyphs</h3>
<div class="pal" id="pal"></div>
<div id="decout"></div>
<p><button id="decsp">space</button> <button id="decbk">⌫</button> <button id="decclr">clear</button></p>
</section>

<section id="how">
<h2>11. How it was found</h2>
<ol>
<li><b>Context.</b> OP u/magicbeaans found the image on Threads and noted that the original poster has Polish and Scottish flags in her bio. The Threads caption itself says it is a personal writing system made at age 11. That pointed to an alphabet for Polish, not a cipher.</li>
<li><b>Thread answers.</b> u/YefimShifrin read the last line as the proverb <i>Gdyby babcia miała koła, to by była rowerem</i> (21 Dec 2026). He then posted the full three-line reading, made with help from r/learnpolish (24 Dec 2026), with annotated images. Earlier comments had guessed a cursive syllabary or abjad (u/SirBackrooms) or Omniglot's "Knot" conscript (u/idiotslob). Neither fits (see §3).</li>
<li><b>Better source.</b> The Reddit image is a phone screenshot. Fetching the public Threads page gave the original 3252×1829 photo and two follow-up posts by the writer: the "blew up" post and the "Let's name it George" reply with a Georgian alphabet chart.</li>
<li><b>Independent glyph reading.</b> I aligned the hi-res photo with the screenshot and the annotated images (scale 0.375, offset 35,395) so the commenter's labels could be compared region by region. I then read each word cluster at 1.3-2.2× zoom and in thresholded form. I started from the short words (I, W, MA, TO, BY) and the repeated endings (-ŁA, -KI, JES-, -EM), fixed A, B, E, I, K, M, O, S, T, W and Y, and then placed the remaining letters in the longer clusters.</li>
<li><b>Dead ends checked.</b> (a) <i>Georgian</i>: the Mkhedruli letters in the writer's own chart do not match the glyph values (Georgian ა, ბ and so on look nothing like V, 8 and so on); the resemblance is only the rounded hooks. (b) <i>Latin letters turned 180°</i>: this fits A (∀ → V) and L (⅂), but not B, I, K, M, O or S, so the script is not a systematic rotation. (c) <i>Syllabary/abjad</i>: ruled out by the one-letter words and the letter-for-letter match of repeated syllables.</li>
</ol>
</section>

<section id="sources">
<h2>12. Sources and credits</h2>
<ul>
<li><b>Writer:</b> Arya, <a href="https://www.threads.com/@aryasilvart">@aryasilvart</a> on Threads (artist). Note post <a href="https://www.threads.com/@aryasilvart/post/DSaeBhijVRs">DSaeBhijVRs</a> (18 Dec 2025 17:42 UTC); follow-ups <a href="https://www.threads.com/@aryasilvart/post/DSavaOdjXbQ">DSavaOdjXbQ</a> ("Let's name it George", 18 Dec 2025) and <a href="https://www.threads.com/@aryasilvart/post/DScO05bDTVF">DScO05bDTVF</a> ("this post blew up", 19 Dec 2025). Texts are in <code>src/threads/threads_posts.json</code>.</li>
<li><b>Reddit post:</b> <a href="https://www.reddit.com/r/codes/comments/1pqeemm/fancy_looking_code/">r/codes 1pqeemm "Fancy looking code"</a> by <a href="https://www.reddit.com/user/magicbeaans/">u/magicbeaans</a>, 19 Dec 2025 (score 2227, 26 comments; 10 were in the saved page).</li>
<li><b>Solution:</b> <a href="https://www.reddit.com/user/YefimShifrin/">u/YefimShifrin</a>: last line identified in <a href="https://www.reddit.com/r/codes/comments/1pqeemm/comment/19ugpmzbzfv50/">comment 21 Dec 2026</a>; full reading "with some help from r/learnpolish" in <a href="https://www.reddit.com/r/codes/comments/1pqeemm/comment/19uloyn7lr9lt/">comment 24 Dec 2026</a>. The helpers in r/learnpolish are not named in the thread, and I could not locate that thread (the Reddit archives were down).</li>
<li><b>This report:</b> independent glyph-by-glyph verification, key table, the ZMĘCZONA analysis and the tools.</li>
</ul>
<h3>All comments in the saved page</h3>
<table><tr><th>User</th><th>Date</th><th class="n">Score</th><th>Comment</th></tr>
__COMMENTS__
</table>
</section>

<section id="open">
<h2>13. Open questions</h2>
<ul>
<li>The letter split inside CHUJ, WCZEŚNIE, the SZCZ of JESZCZE, the CZ of ZMĘCZONA, the end of PANCAKES, GD in GDYBY and REM in ROWEREM is unresolved (see §6). G, H, U, Ć and Ę occur only once. A chart from the writer would settle them. She replied to commenters on Threads (57 replies), and the replies are not visible without logging in.</li>
<li>Do B and P really share a glyph, or does a detail separate them?</li>
<li>Is the dot after DOŚĆ Ć's mark (my reading) or a full stop?</li>
<li>Her painting in the "blew up" post (a golden retriever, <a href="https://www.threads.com/@aryasilvart/post/DScO05bDTVF">DScO05bDTVF</a>) has two lines of calligraphic script in the sky, in a more formal style of the same(?) system. A crop is in <code>src/threads/DScO05bDTVF_sky_text_crop.jpg</code>. It is not part of this puzzle and I have not read it.</li>
</ul>
</section>

<section id="files">
<h2>14. Files</h2>
<ul class="small">
<li><code>src/reddit/</code>: the post image, u/YefimShifrin's two annotated images, <code>thread.json</code> (post and comments extracted from the saved page).</li>
<li><code>src/threads/</code>: the full-size photo (webp), metadata and texts of the writer's posts, the sky-text crop.</li>
<li><code>work/</code>: <code>extract_thread.py</code>, <code>zoom.py</code> / <code>binz.py</code> / <code>sbs.py</code> / <code>compare.py</code> (inspection crops), <code>align_check.py</code> (photo ↔ screenshot alignment), <code>segmentation.py</code> (letter boxes), <code>key.py</code> (glyph key), <code>build_assets.py</code>, <code>build_report.py</code>.</li>
<li><code>results/transcription.json</code>: words, letters, boxes, confidence, crop paths. <code>img/</code>: display image, overlay, word and letter crops.</li>
</ul>
</section>
<p class="small muted" style="margin:40px 0 30px">Report generated by <code>work/build_report.py</code>.</p>
</main>
<script>
const DATA = __DATA__;
(function(){
  // ---------- visualizer
  const viz = document.getElementById('viz'), W = DATA.size[0], H = DATA.size[1];
  const pl = document.getElementById('plines'), info = document.getElementById('vinfo');
  const boxes = {}, spans = {}, wboxes = {};
  let tag = document.createElement('div'); tag.className = 'tag'; tag.style.display = 'none'; viz.appendChild(tag);
  function pct(b){ return {left:(b[0]/W*100)+'%', top:(b[1]/H*100)+'%', width:((b[2]-b[0])/W*100)+'%', height:((b[3]-b[1])/H*100)+'%'}; }
  const CONFN = {h:'clear', m:'probable', l:'position only'};
  DATA.lines.forEach((line, li) => {
    const div = document.createElement('div'); div.className = 'pline';
    line.forEach((w, wi) => {
      const wb = document.createElement('div'); wb.className = 'bx w'; Object.assign(wb.style, pct(w.box)); viz.appendChild(wb); wboxes[li+'_'+wi] = wb;
      const ws = document.createElement('span'); ws.className = 'wd';
      w.letters.forEach((l, k) => {
        const id = li+'_'+wi+'_'+k;
        const b = document.createElement('div'); b.className = 'bx l '+l.f; Object.assign(b.style, pct(l.b)); b.dataset.id = id; viz.appendChild(b); boxes[id] = b;
        const s = document.createElement('span'); s.className = 'ch '+l.f; s.textContent = l.c; s.dataset.id = id; ws.appendChild(s); spans[id] = s;
      });
      div.appendChild(ws); div.appendChild(document.createTextNode(' '));
    });
    pl.appendChild(div);
  });
  let cur = null;
  function show(id){
    if (cur){ boxes[cur].classList.remove('on'); spans[cur].classList.remove('on'); const [a,b] = cur.split('_'); wboxes[a+'_'+b].classList.remove('on'); }
    cur = id; if (!id){ tag.style.display='none'; return; }
    const [li, wi, k] = id.split('_').map(Number); const w = DATA.lines[li][wi], l = w.letters[k];
    boxes[id].classList.add('on'); spans[id].classList.add('on'); wboxes[li+'_'+wi].classList.add('on');
    tag.textContent = l.c; tag.style.display = 'block'; tag.style.left = ((l.b[0]+l.b[2])/2/W*100)+'%'; tag.style.top = (l.b[1]/H*100)+'%';
    const kk = DATA.key[l.c];
    info.innerHTML = '<img src="'+l.img+'" alt=""><div><b style="font:700 20px monospace">'+l.c+'</b> in <b>'+w.word+'</b> (letter '+(k+1)+'/'+w.letters.length+') &middot; '+CONFN[l.f]+'<br><span class="small muted">key form: '+(kk?kk.name:'?')+'</span></div>';
  }
  Object.values(spans).forEach(s => { s.addEventListener('mouseenter', () => show(s.dataset.id)); s.addEventListener('click', () => show(s.dataset.id)); });
  Object.values(boxes).forEach(b => { b.addEventListener('mouseenter', () => show(b.dataset.id)); b.addEventListener('click', () => show(b.dataset.id)); });
  document.getElementById('showall').addEventListener('change', e => viz.classList.toggle('showall', e.target.checked));

  // ---------- encoder
  const NS = 'http://www.w3.org/2000/svg';
  const encin = document.getElementById('encin'), encout = document.getElementById('encout'), lig = document.getElementById('lig'), sz = document.getElementById('sz');
  const NA = new Set(DATA.na);
  function glyphPath(ch){ return DATA.key[ch] ? DATA.key[ch].svg : null; }
  function render(){
    encout.innerHTML = '';
    const txt = encin.value.toUpperCase();
    const size = +sz.value, L = lig.checked;
    const words = txt.split(/(\s+)/);
    const svg = document.createElementNS(NS, 'svg');
    let x = 10, y = 20, rowH = 175, maxW = Math.max(600, encout.clientWidth - 20) * 100 / size, maxX = 0;
    const g = document.createElementNS(NS, 'g'); svg.appendChild(g);
    for (const w of words){
      if (/^\s+$/.test(w)){ x += L ? 70 : 50; continue; }
      if (!w) continue;
      const chars = [...w];
      const est = chars.length * (L ? 55 : 95);
      if (x + est > maxW && x > 10){ x = 10; y += rowH; }
      for (const ch of chars){
        if (/[.,;:!?'"()\-]/.test(ch)){
          const t = document.createElementNS(NS, 'text'); t.setAttribute('x', x+5); t.setAttribute('y', y+100); t.textContent = ch; t.setAttribute('style','fill:#333'); g.appendChild(t); x += 30; continue;
        }
        const d = glyphPath(ch);
        const sub = document.createElementNS(NS, 'g');
        const dy = (L && ch === 'E') ? -38 : 0;
        sub.setAttribute('transform', 'translate('+x+','+(y+dy)+')');
        if (d){ const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); sub.appendChild(p); }
        else {
          const r = document.createElementNS(NS, 'path'); r.setAttribute('d', 'M15 25 H85 V105 H15 Z'); r.setAttribute('class', 'ph'); sub.appendChild(r);
          const t = document.createElementNS(NS, 'text'); t.setAttribute('x', 38); t.setAttribute('y', 78); t.textContent = ch; sub.appendChild(t);
        }
        g.appendChild(sub);
        x += L ? (ch === 'E' ? 18 : 46) : 95;
        maxX = Math.max(maxX, x + 60);
      }
    }
    const totalH = y + rowH;
    svg.setAttribute('viewBox', '0 0 '+Math.max(maxX, 200)+' '+totalH);
    svg.setAttribute('width', Math.max(maxX, 200) * size / 100); svg.setAttribute('height', totalH * size / 100);
    encout.appendChild(svg);
  }
  encin.addEventListener('input', render); lig.addEventListener('change', render); sz.addEventListener('input', render); render();

  // ---------- decoder palette
  const pal = document.getElementById('pal'), dec = document.getElementById('decout');
  let decoded = '';
  const order = 'AĄBCĆDEĘFGHIJKLŁMNŃOÓPQRSŚTUVWXYZŹŻ';
  for (const ch of order){
    if (!DATA.key[ch]) continue;
    const b = document.createElement('button');
    b.innerHTML = '<svg viewBox="0 0 100 130" width="30" height="39"><path d="'+DATA.key[ch].svg+'" style="fill:none;stroke:#333;stroke-width:7;stroke-linecap:round;stroke-linejoin:round"/></svg>'+DATA.key[ch].name.split(' ')[0];
    b.title = DATA.key[ch].name; b.addEventListener('click', () => { decoded += ch; dec.textContent = decoded; });
    pal.appendChild(b);
  }
  document.getElementById('decsp').onclick = () => { decoded += ' '; dec.textContent = decoded; };
  document.getElementById('decbk').onclick = () => { decoded = [...decoded].slice(0, -1).join(''); dec.textContent = decoded; };
  document.getElementById('decclr').onclick = () => { decoded = ''; dec.textContent = decoded; };
})();
</script>
</body>
</html>
'''
zm = [w for w in T['lines'][1] if w['word'] == 'ZMĘCZONA'][0]['crop']
page = (PAGE.replace('__KEYROWS__', key_rows()).replace('__REVROWS__', reverse_rows()).replace('__TRANS__', transcription_html())
        .replace('__COMMENTS__', comments_html()).replace('__NA__', ', '.join(NOT_ATTESTED)).replace('__NLL__', str(n_l)).replace('__NL__', str(n_letters))
        .replace('__NH__', str(n_h)).replace('__NM__', str(n_m)).replace('__ZMCROP__', zm)
        .replace('__DATA__', json.dumps(DATA, ensure_ascii=False)))
open('index.html', 'w').write(page)
print('index.html', len(page), 'bytes; letters', n_letters, n_h, n_m, n_l)
