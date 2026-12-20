# Build index.html from results/glyphs.json (run work/build_assets.py first).
#   /opt/homebrew/bin/python3.11 -I work/build_report.py <report-folder>
import sys, os, json, html, collections

root = os.path.abspath(sys.argv[1])
data = json.load(open(os.path.join(root, "results", "glyphs.json")))
check = open(os.path.join(root, "results", "key_check.txt")).read()

# canonical example glyph per letter (line_word_glyph) used by the encoder
CANON = {"a": "02_1_5", "b": "00_1_0", "c": "03_1_0", "d": "01_1_1", "e": "01_3_0", "g": "00_1_7",
         "h": "00_1_4", "i": "02_1_3", "k": "04_2_3", "l": "00_2_5", "m": "02_1_0", "n": "02_1_9",
         "o": "08_1_3", "p": "05_1_0", "r": "08_1_2", "s": "07_1_2", "t": "08_1_0", "u": "09_1_1",
         "w": "04_2_0", "y": "04_1_5"}

DESC = {  # token -> (shape description, how it seems to relate to the Latin letter)
    "ᴧ":  ("bare caret, two strokes meeting at the top", "capital A without its crossbar"),
    "ᴗ":  ("open cup (once only, in ADORATION)", "the caret drawn as a cup? uncertain"),
    "δ":  ("tall loop with a flick at the top (δ / 8)", "a looped b"),
    "(":  ("round bracket; also drawn as Γ (COLOR)", "C"),
    "ρ":  ("p-shape: stem below the line, bowl at the top", "d turned half a turn"),
    "ı:": ("short stroke followed by a colon", "E cut down to its stem, its arms reduced to dots"),
    "6":  ("closed loop: 6, θ, ℮ or B shape", "a looped g"),
    "ll": ("two short upright strokes, joined at the foot in NIGHT", "H without its crossbar"),
    "+":  ("small cross, usually with a dot", "i, with a crossbar added (the dot is kept)"),
    "ᴧᴗ": ("caret whose right leg curls up into a cup, one or two dots inside", "k? (no obvious source)"),
    "L·": ("L with a dot or dash inside or beside it", "L, dotted to tell it from t"),
    "W":  ("W or w, often with a dot over it; tall first stroke in MEDITATION", "M turned upside down"),
    "ᴧ̇": ("caret or arch with a dot or dash above it", "n, dotted to tell it from a"),
    "o":  ("o; ⊙ with a dot inside in MEDITATION and ADORATION", "o"),
    "ı̇": ("short upright stroke, dot above it on the left", "P cut down to its stem, bowl reduced to a dot"),
    "P":  ("P; slanted ϱ in RITUAL and MORNING", "R without its leg"),
    "S":  ("S, ʃ or a reversed bracket )", "s"),
    "L":  ("plain L, often with a long foot", "lowercase t without its crossbar"),
    "ʉ":  ("u or a small oval crossed by a bar", "u"),
    "ɰ":  ("w whose first stroke drops far below the line", "w"),
    "/̈":  ("slanted stroke with one or two dots or dashes above", "Y cut down to its long stroke"),
    "ᴧᴖ̇": ("caret joined to a dotted arch, like μ or m", "ligature a + n"),
    "ᴖᴖ̈": ("double arch with two dots, like m̈", "ligature n + n"),
    "Ŀ":  ("L with a small inner stroke and a dot", "ll? (or just l)"),
}

# gather occurrences
occ = collections.defaultdict(list)   # token -> list of glyph ids
for li, L in enumerate(data["lines"]):
    for wi, W in enumerate(L["words"]):
        for gi, g in enumerate(W["glyphs"]):
            if g["t"]:
                occ[g["t"]].append(f"{li:02d}_{wi}_{gi}")
key = data["key"]
letters = sorted(set(v for v in key.values() if len(v) == 1))

def esc(s): return html.escape(s, quote=True)

# ---- key table A: letter -> glyphs
rowsA = []
for ch in "abcdefghijklmnopqrstuvwxyz":
    toks = [t for t, v in key.items() if v == ch]
    if not toks:
        rowsA.append(f'<tr class="na"><td class="L">{ch.upper()}</td><td colspan="4" class="muted">not on the note</td></tr>')
        continue
    for k, t in enumerate(toks):
        ex = "".join(f'<img src="img/g/{gid}.jpg" alt="{esc(t)}" title="{gid}">' for gid in occ[t])
        more = ""
        lt = f'<td class="L" rowspan="{len(toks)}">{ch.upper()}</td>' if k == 0 else ""
        rowsA.append(f'<tr>{lt}<td class="gn">{esc(t)}</td><td class="ex">{ex}{more}</td>'
                     f'<td class="n">{len(occ[t])}</td><td class="small">{esc(DESC[t][0])}; <i>{esc(DESC[t][1])}</i></td></tr>')
for t, v in key.items():
    if len(v) > 1:
        ex = "".join(f'<img src="img/g/{gid}.jpg" alt="{esc(t)}">' for gid in occ[t])
        rowsA.append(f'<tr><td class="L lig">{v.upper()}</td><td class="gn">{esc(t)}</td><td class="ex">{ex}</td>'
                     f'<td class="n">{len(occ[t])}</td><td class="small">{esc(DESC[t][0])}; <i>{esc(DESC[t][1])}</i></td></tr>')
tableA = "\n".join(rowsA)

# ---- key table B: glyph -> value
rowsB = []
for t, v in sorted(key.items(), key=lambda kv: (len(kv[1]) > 1, kv[1])):
    rowsB.append(f'<tr><td class="gn">{esc(t)}</td><td class="L">{v.upper()}</td><td class="n">{len(occ[t])}</td>'
                 f'<td class="small">{esc(DESC[t][0])}</td></tr>')
rowsB.append('<tr><td class="gn">• – / 1 2</td><td class="L">·</td><td class="n"></td><td class="small">bullets, dashes, slash and the digits 1 and 2 are ordinary handwriting</td></tr>')
rowsB.append('<tr><td class="gn">#</td><td class="L">?</td><td class="n">1</td><td class="small">scribbled-out glyph in front of WEEKLY (a false start)</td></tr>')
tableB = "\n".join(rowsB)

# ---- transcription strips + token text
strips = []
token_lines = []
for li, L in enumerate(data["lines"]):
    figs = []
    tl = []
    for wi, W in enumerate(L["words"]):
        toks = [g["t"] or g["p"] for g in W["glyphs"]]
        plain = "".join(g["p"] for g in W["glyphs"])
        isword = any(g["t"] for g in W["glyphs"])
        gl = "".join(f'<span class="gt">{esc(g["t"] or g["p"])}</span>' for g in W["glyphs"])
        figs.append(f'<figure class="word{"" if isword else " punct"}"><img src="img/{W["img"]}" alt="{esc(plain)}">'
                    f'<figcaption><span class="gl">{gl}</span><b>{esc(plain.upper() if isword else plain)}</b></figcaption></figure>')
        if isword:
            tl.append(" ".join(g["t"] for g in W["glyphs"]))
    strips.append(f'<div class="bline {L["ink"]}"><span class="ln">{li + 1}</span>{"".join(figs)}</div>')
    token_lines.append(" | ".join(tl))
strips_html = "\n".join(strips)
token_text = "\n".join(token_lines)

reading_txt = """• Banishing ritual morning/night
     – add grounding element
• Meditation
     – color adoration
     – energy work
• Prayer
• Daily reading
     – casting
     – tarot
     – numerology"""
reading_txt2 = """<s class="muted">✗</s> Weekly
1–2 spell work
beginning/end cleansing
     – bath"""

T = "https://www.reddit.com/r/whatisit/comments/1wm09tr/found_this_note_at_my_job_and_was_wondering_if/"
def cl(cid): return T + cid + "/"

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Note found at work: a home-made alphabet hiding a witchcraft practice plan</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#6b3fa0;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --pen:#1d2b8f;--orange:#b4501a;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#c4a3ef;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--pen:#9fb0ff;--orange:#f0a070}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1120px;margin:0 auto;padding:0 22px}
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
.answer{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0;border-radius:10px;overflow:hidden;border:1px solid var(--line);background:#fffef9}
@media (max-width:760px){.answer{grid-template-columns:1fr}}
.answer>div{padding:16px 22px;white-space:pre;font:500 19px/1.6 "Bradley Hand","Segoe Print","Comic Sans MS",cursive}
.answer .blue{color:#1d2b8f} .answer .orange{color:#b4501a;border-left:1px dashed #e5d9c3}
.answer .hd{display:block;font:600 11px/1.2 -apple-system,Segoe UI,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8a8f98;margin-bottom:6px;white-space:normal}
nav.toc{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin-top:22px}
nav.toc ol{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}
@media (max-width:700px){nav.toc ol{columns:1}}
.twocol{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}
@media (max-width:820px){.twocol{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}
table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}
th,td{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
td.L{font:700 19px var(--mono);color:var(--accent);width:48px;text-align:center}
td.L.lig{font-size:15px}
td.gn{font-family:var(--mono);font-size:18px;width:70px;white-space:nowrap}
td.ex img{height:40px;width:auto;margin:1px;border-radius:3px;vertical-align:middle}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;width:50px}
tr.na td{opacity:.6}
.bline{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:flex-end;padding:10px 0;border-bottom:1px solid var(--line)}
.bline .ln{width:22px;color:var(--muted);font-size:12px;align-self:center}
.bline.orange .ln{color:var(--orange)}
.word{margin:0}
.word img{display:block;height:46px;width:auto;border-radius:4px}
.word figcaption{display:flex;flex-direction:column;align-items:center;margin-top:3px}
.word .gl{font-family:var(--mono);font-size:12px;color:var(--muted)}
.word .gt{padding:0 2px}
.word b{font-size:14px;letter-spacing:.1em;color:var(--accent)}
.word.punct b{color:var(--muted)}
/* visualizer */
.viz{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:20px;align-items:start}
@media (max-width:860px){.viz{grid-template-columns:1fr}}
.photo{position:relative;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#ddd}
.photo img{display:block;width:100%;height:auto}
.photo svg{position:absolute;inset:0;width:100%;height:100%}
.photo rect{fill:transparent;stroke:transparent;stroke-width:1.5;cursor:pointer}
.photo.boxes rect.gly{stroke:#7c4dbb66}
.photo rect.hl{fill:#ffd54a55;stroke:#c48a00}
.photo rect.hl2{fill:#ff6b6b55;stroke:#c62828}
.photo text{font:700 15px var(--mono);fill:#6b3fa0;paint-order:stroke;stroke:#fffef6;stroke-width:3px;pointer-events:none;text-anchor:middle}
.photo.noletters text{display:none}
.controls{display:flex;gap:16px;font-size:13px;color:var(--muted);margin-top:6px;flex-wrap:wrap}
.reading{position:sticky;top:10px}
.rline{font:16px/1.9 var(--mono);white-space:pre-wrap}
.rline .lt{cursor:pointer;border-radius:3px;padding:0 1px}
.rline .lt.hl{background:#ffd54a88}
.rline .lt.hl2{background:#ff6b6b88}
.rline.orange{color:var(--orange)} .rline.blue{color:var(--pen)}
.detail{margin-top:10px;border-top:1px solid var(--line);padding-top:10px;min-height:120px}
.detail img{height:72px;border-radius:4px;margin:2px}
.detail .big{font:700 26px var(--mono);color:var(--accent)}
/* codec */
textarea{width:100%;font:15px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}
#enc-img{background:#fffef9;border:1px solid var(--line);border-radius:8px;padding:10px;margin-top:8px;min-height:70px;display:flex;flex-wrap:wrap;align-items:flex-end;gap:2px 0}
#enc-img img{height:44px;width:auto}
#enc-img .sp{width:20px} #enc-img .br{flex-basis:100%;height:6px}
#enc-img .x{height:44px;min-width:24px;display:inline-flex;align-items:center;justify-content:center;color:#999;border:1px dashed #bbb;border-radius:3px;font:600 16px var(--mono);padding:0 3px}
.out{font:15px/1.6 var(--mono);background:var(--soft);border-radius:6px;padding:8px 10px;margin-top:6px;white-space:pre-wrap;word-break:break-word;min-height:2.2em}
.ok{color:var(--good);font-weight:600} .bad{color:#c62828;font-weight:600}
button{font:inherit;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
ul.notes li{margin:6px 0}
pre.check{font:12.5px/1.45 var(--mono);background:var(--soft);padding:10px 12px;border-radius:6px;overflow-x:auto;white-space:pre-wrap}
footer{max-width:1120px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}
</style>
</head>
<body>
<header>
<h1>Note found at work: a home-made alphabet hiding a witchcraft practice plan</h1>
<div class="sub">Source: <a href="__T__">“found this note at my job and was wondering if anyone could tell what language it’s in”</a>,
r/whatisit, posted 2026-09-21 by <a href="https://www.reddit.com/user/aidenblairexx/">u/aidenblairexx</a> (“i can’t tell if it’s a language or a secret code”). Photo from that post.</div>
<div class="status">Deciphered: English written in a private “clipped Latin” alphabet, one glyph per letter</div>
</header>
<main>

<section id="answer">
<h2>What it says</h2>
<div class="answer">
<div class="blue"><span class="hd">blue pen</span>__R1__</div>
<div class="orange"><span class="hd">orange pen, added below</span>__R2__</div>
</div>
<p>It is neither a foreign language nor a code invented to hide something important. It is someone’s <b>personal spiritual / witchcraft practice routine</b>: a daily list (a banishing ritual morning and night with a grounding step, meditation, prayer, and a “daily reading” by casting, tarot or numerology) and a weekly list (one or two spell workings, a cleansing at the start and end of the week, a bath). The writer put it into an alphabet of their own, the kind people use to keep a “book of shadows” private.</p>
<p class="muted small">All 25 words come out of one fixed key: 156 glyphs, 20 letters plus three joined-letter forms, and no glyph is ever read two ways. One glyph is doubtful: the 5th letter of ADORATION (see <a href="#open">open questions</a>). Credit to <a href="__C_FIT__">u/Fit_Cut_4238</a>, who read line 4 as “color adoption” in the thread. “Color” is right, and that comment is where the decipherment started.</p>
</section>

<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#source">Source and citations</a></li>
<li><a href="#method">How it was read</a></li>
<li><a href="#viz">Visualizer: photo with reading</a></li>
<li><a href="#transcription">Glyph-by-glyph transcription</a></li>
<li><a href="#key">Full key table (both directions)</a></li>
<li><a href="#codec">Encoder / decoder</a></li>
<li><a href="#ruled-out">What it is not: ruled-out readings</a></li>
<li><a href="#open">Open questions</a></li>
<li><a href="#files">Files</a></li>
</ol>
</nav>

<section id="source">
<h2>Source and citations</h2>
<ul class="notes">
<li>Post: <a href="__T__">r/whatisit 1wm09tr</a>, “found this note at my job and was wondering if anyone could tell what language it’s in”, by <a href="https://www.reddit.com/user/aidenblairexx/">u/aidenblairexx</a>, 2026-09-21 (flair “New, what is it?”). Body: “i can’t tell if it’s a language or a secret code”.</li>
<li>Image: <a href="https://i.redd.it/kz2me6debsqh1.jpeg">https://i.redd.it/kz2me6debsqh1.jpeg</a> (3024×4032, kept as <a href="src/kz2me6debsqh1.jpeg">src/kz2me6debsqh1.jpeg</a>).</li>
<li>Post and comment data from the Arctic Shift Reddit archive:
 <a href="https://arctic-shift.photon-reddit.com/api/posts/ids?ids=1wm09tr">posts/ids?ids=1wm09tr</a> and
 <a href="https://arctic-shift.photon-reddit.com/api/comments/search?link_id=1wm09tr&amp;limit=100&amp;sort=asc">comments/search?link_id=1wm09tr</a>
 (saved as <a href="src/post.json">src/post.json</a>, <a href="src/comments.json">src/comments.json</a>).</li>
<li>All six comments in the thread (none solved it, and the OP never replied):
 <ul>
 <li><a href="__C_AUTO__">AutoModerator</a>: standard “reply solved!” notice.</li>
 <li><a href="__C_FAR__">u/Far-Philosopher4559</a>: “Idk calculus?”</li>
 <li><a href="__C_FIT__">u/Fit_Cut_4238</a>: “I see color adoption”. This is the first correct reading of any word on the note (line 4, “color ad…tion”).</li>
 <li><a href="__C_PINE__">u/PineConeOPinyons</a>: “Looks like Ikea assembly instructions for the Böurken.” (a joke)</li>
 <li><a href="__C_TEX__">u/IntheHotofTexas</a>: “I’d guess medical… prescription scrawl”.</li>
 <li><a href="__C_BAJA__">u/BajaGadget</a>: “Might be old school shorthand.”</li>
 </ul></li>
<li>The OP’s other posts and comments in the archive (<code>posts/search?author=aidenblairexx</code>, <code>comments/search?author=aidenblairexx</code>) say nothing more about the note. There is no follow-up, no cross-post and no answer from the writer.</li>
</ul>
</section>

<section id="method">
<h2>How it was read</h2>
<div class="twocol">
<div>
<ol>
<li><b>Layout says English list.</b> Bullets, indented dashes, a slash between alternatives (“morning/night”, “beginning/end”), the range “1–2”, and words of 3 to 11 glyphs. Most glyphs are clipped Latin letters (L, P, o, S, W, +, a bare caret ᴧ), many with a dot or two. That points to an English text in a private alphabet, not a foreign script.</li>
<li><b>Endings.</b> Seven words end in the same three glyphs <span class="mono">+ ᴧ̇ 6</span>: that is the English ending <b>-ING</b> (i, n, g). Two words end in <span class="mono">L + o ᴧ̇</span>: that is <b>-TION</b> (t, i, o, n). The two agree on + = i and dotted ᴧ̇ = n.</li>
<li><b>First words.</b> With those letters, <span class="mono">ᴧ ρ ρ</span> after a dash is <b>ADD</b> (so ᴧ = a and ρ = d), and the 10-glyph bullet word <span class="mono">W ı: ρ + L ᴧ L + o ᴧ̇</span> can only be <b>MEDITATION</b> (m, e). Then <span class="mono">L ᴧ P o L</span> = <b>TAROT</b> (P = r), and line 4 is <b>COLOR</b>, as u/Fit_Cut_4238 saw.</li>
<li><b>The theme does the rest.</b> Once TAROT and MEDITATION are in, every remaining word is a spiritual-practice word that fits the letters already known: CASTING, ENERGY WORK, NUMEROLOGY, GROUNDING ELEMENT, PRAYER, DAILY READING, RITUAL, MORNING/NIGHT, BANISHING, WEEKLY, SPELL WORK, BEGINNING/END CLEANSING, BATH.</li>
<li><b>Check.</b> The transcription in <a href="work/glyph_data.py">work/glyph_data.py</a> is decoded through the key by <a href="work/build_assets.py">work/build_assets.py</a>. Every glyph class has exactly one value, and every word is a correctly spelled English word (output in <a href="results/key_check.txt">results/key_check.txt</a>, copied at the end of this section).</li>
</ol>
</div>
<div>
<h3 style="margin-top:0">How the alphabet seems to be built</h3>
<p>Most letters are ordinary Latin letters with a stroke <b>removed</b>, turned upside down, or cut down to a stem. Dots and dashes are then <b>added</b> to tell apart the shapes that became too alike:</p>
<ul class="notes small">
<li>Crossbar dropped: <b>A → ᴧ</b>, <b>H → ll</b>, <b>t → L</b>. The cross turns up on <b>i → +</b> instead.</li>
<li>Leg dropped: <b>R → P</b>. Turned: <b>d → ρ</b> (a p), <b>M → W</b>.</li>
<li>Cut down to a stem plus dots: <b>E → ı:</b>, <b>P → ı̇</b>, <b>Y → /̈</b>.</li>
<li>Dot added to tell look-alikes apart: <b>ᴧ</b> = a but <b>ᴧ̇</b> = n; <b>L</b> = t but <b>L·</b> = l.</li>
<li>Kept as they are: <b>C</b> “(”, <b>O</b>, <b>S</b>, <b>U</b> (often barred), <b>W</b> (long first stroke). B and G are looped shapes (δ, 6/θ) and K is a curled caret.</li>
<li>Letters can join: <b>AN</b> (BANISHING, CLEANSING) is written as one μ-like glyph, and <b>NN</b> (BEGINNING) as a dotted double arch.</li>
</ul>
<p class="small muted">This is my reading of the shapes, not something the writer has confirmed, but it explains why a reader “almost” sees English in it (“colop apoption”).</p>
</div>
</div>
<details><summary class="small">Key-check output (results/key_check.txt)</summary><pre class="check">__CHECK__</pre></details>
</section>

<section id="viz">
<h2>Visualizer: photo with reading</h2>
<p class="note">Hover or tap a glyph on the photo, or a letter in the reading, to light up <b>every</b> glyph of that letter on both sides, with close-ups below the reading.</p>
<div class="viz">
<div>
<div class="photo" id="photo"><img src="img/note.jpg" alt="The note: blue-ink list at the top, orange-ink additions below, written in the private alphabet"><svg id="ov" viewBox="0 0 __NW__ __NH__" preserveAspectRatio="none"></svg></div>
<div class="controls">
<label><input type="checkbox" id="tglLetters" checked> letters on photo</label>
<label><input type="checkbox" id="tglBoxes"> show glyph boxes</label>
</div>
</div>
<div class="card reading">
<div id="reading"></div>
<div class="detail" id="detail"><span class="muted">Hover a glyph…</span></div>
</div>
</div>
</section>

<section id="transcription">
<h2>Glyph-by-glyph transcription</h2>
<p class="small muted">Each word cut from the photo (contrast raised), with my glyph labels and the letters. Lines 1–10 are in blue pen, 11–14 in orange pen. The glyph labels are Unicode look-alikes: <span class="mono">ᴧ̇</span> = caret with a dot above, <span class="mono">ı:</span> = stroke followed by a colon, <span class="mono">L·</span> = L with a dot, <span class="mono">6</span> = the g-loop, <span class="mono">#</span> = scribbled-out glyph.</p>
__STRIPS__
<h3>Token transcription (the decoder’s input format)</h3>
<p class="small muted">One text line per line of the note; glyphs separated by spaces, words by “|”. Bullets, dashes, the slash and the digits are left out.</p>
<pre class="check" id="tokens">__TOKENS__</pre>
</section>

<section id="key">
<h2>Full key table</h2>
<h3>Letter → glyph (with every occurrence cut from the photo)</h3>
<table>
<thead><tr><th>Letter</th><th>Glyph</th><th>Occurrences on the note</th><th class="n">#</th><th>Shape; <i>apparent origin</i></th></tr></thead>
<tbody>
__TABLEA__
</tbody></table>
<h3>Glyph → letter</h3>
<table>
<thead><tr><th>Glyph</th><th>Value</th><th class="n">#</th><th>Shape</th></tr></thead>
<tbody>
__TABLEB__
</tbody></table>
<p class="small muted">F, J, Q, V, X and Z do not occur on the note, so their shapes are unknown. Variants seen within one letter (θ vs 6 vs B for g, P vs ϱ for r, ( vs Γ vs ) for c and s, o vs ⊙) look like ordinary handwriting variation: each variant only ever stands for the same letter.</p>
</section>

<section id="codec">
<h2>Encoder / decoder</h2>
<div class="twocol">
<div class="card">
<h3 style="margin-top:0">Write English in the alphabet</h3>
<textarea id="enc-in" rows="3">Banishing ritual morning/night
Daily reading: tarot</textarea>
<div id="enc-img"></div>
<div class="small muted" style="margin-top:6px">Glyph tokens (copy into the decoder):</div>
<div class="out" id="enc-tok"></div>
<div class="small" id="enc-rt"></div>
<p class="small muted">Images are real glyphs cut from the note, one sample per letter. Letters that never appear on the note (F J Q V X Z) are shown as dashed boxes. The joined forms AN and NN are optional in the original, so the encoder writes letters separately.</p>
</div>
<div class="card">
<h3 style="margin-top:0">Read a token transcription</h3>
<textarea id="dec-in" rows="8"></textarea>
<div style="margin-top:6px"><button id="dec-note">load the whole note</button> <button id="dec-go">decode</button></div>
<div class="out" id="dec-out"></div>
<p class="small muted">Tokens are the labels used in the <a href="#key">key</a>, separated by spaces, words by “|”. Unknown tokens come out as “?”.</p>
</div>
</div>
</section>

<section id="ruled-out">
<h2>What it is not: ruled-out readings</h2>
<ul class="notes">
<li><b>Not a natural language or script.</b> Some glyphs look like Greek or IPA letters (δ, θ, λ, μ, ɰ), but the values do not match: θ is G and λ is A. A Latin reading at face value gives “colop apoption”, “ıPᴧıı:P”, which is not English and not any other language. The phrases only make sense once the letters are read through the key.</li>
<li><b>Not shorthand</b> (Gregg, Pitman, Teeline: <a href="__C_BAJA__">u/BajaGadget</a>’s guess). Every word is spelled out in full, letter by letter, with double letters (ADD, SPELL, BEGINNING) and unstressed vowels (MEDITATION, NUMEROLOGY). Shorthand systems usually drop such letters and write joined outlines, not separate letters.</li>
<li><b>Not a prescription or medical note</b> (<a href="__C_TEX__">u/IntheHotofTexas</a>), <b>not calculus</b> (<a href="__C_FAR__">u/Far-Philosopher4559</a>): there are no doses, units, drug names or formulas, only words.</li>
<li><b>Not a published occult alphabet</b> (Theban “witches’ alphabet”, runes, Malachim, Celestial, Passing the River). Each of those has its own fixed set of letter shapes, and these glyphs do not follow any of them. More tellingly, most glyphs here are Latin letters with the <i>same</i> value, clipped or dotted (L = t, P = r, ᴧ = a, o = o, S = s). The alphabet is personal.</li>
<li><b>Not upside-down or mirror writing.</b> Only d (ρ) and m (W) are turned. a, e, n, t, r and the rest are not, and the word order and line order are normal.</li>
<li><b>Not a letter-for-letter shift</b> (Caesar, Atbash, keyword alphabet): letters keep their own values wherever the shape survives (C, O, S, U, W), so there is no shifted alphabet underneath.</li>
</ul>
</section>

<section id="open">
<h2>Open questions</h2>
<ul class="notes">
<li><b>ADORATION or ADOPTION (line 4)?</b> The glyphs are <span class="mono">ᴧ ρ o P ᴗ L + o ᴧ̇</span>. The 4th glyph is the writer’s R (the same P as in COLOR, TAROT and PRAYER), and the writer’s P is a dotted stroke (PRAYER, SPELL), so “adoption” does not fit the key. The 5th glyph is an undotted cup, which matches nothing else on the note. Reading it as a carelessly drawn ᴧ (A) gives ADORATION, the only English word that fits. “Color adoration” is not a set phrase, so this line is the least certain part of the reading.</li>
<li><b>Glyph before WEEKLY.</b> It is scribbled out. It looks like a false start (perhaps a P or δ) and has no reading.</li>
<li><b>SPELL.</b> The last glyph is an L with an extra small stroke and a dot. I read it as a doubled L (LL). It could also be a single L, giving “spel work”.</li>
<li><b>CASTING</b> under “Daily reading” sits next to tarot and numerology. So it probably means casting lots, runes or bones for divination, not casting spells (spells are in the weekly list).</li>
<li><b>Who wrote it and why at work</b>: unknown. The OP found it at their job and never followed up. Morning and evening banishing rituals, grounding and cleansing baths are common in ceremonial magic and modern witchcraft routines, which fits the list, but nothing on the note names a tradition.</li>
</ul>
</section>

<section id="files">
<h2>Files</h2>
<ul class="notes small">
<li><a href="src/">src/</a>: the post photo and the archived post/comment JSON.</li>
<li><a href="work/components.py">work/components.py</a>, <a href="work/lines.py">work/lines.py</a>: ink segmentation used to place the glyph boxes (<a href="results/components.json">results/components.json</a>).</li>
<li><a href="work/glyph_data.py">work/glyph_data.py</a>: the transcription (boxes, glyph classes, letters) and the key.</li>
<li><a href="work/build_assets.py">work/build_assets.py</a>: consistency check (<a href="results/key_check.txt">results/key_check.txt</a>), crops in <a href="img/">img/</a>, box overlay (<a href="results/overlay_check.jpg">results/overlay_check.jpg</a>).</li>
<li><a href="work/build_report.py">work/build_report.py</a>: writes this page.</li>
</ul>
</section>
</main>
<footer>Report updated 2026-12-20. Decipherment by this report; the first correct word (“color”) is from u/Fit_Cut_4238 in the Reddit thread.</footer>

<script>
const DATA = __DATA__;
const CANON = __CANON__;
const KEY = DATA.key;
// ---------- visualizer
const svg = document.getElementById('ov'), photo = document.getElementById('photo');
const NS = 'http://www.w3.org/2000/svg';
const byVal = {};   // value -> [ {rect, span, img} ]
const reading = document.getElementById('reading');
DATA.lines.forEach((L, li) => {
  const row = document.createElement('div'); row.className = 'rline ' + L.ink;
  L.words.forEach((W, wi) => {
    if (wi) row.appendChild(document.createTextNode(' '));
    W.glyphs.forEach((g, gi) => {
      const [x, y, w, h] = g.box;
      const r = document.createElementNS(NS, 'rect');
      r.setAttribute('x', x); r.setAttribute('y', y); r.setAttribute('width', w); r.setAttribute('height', h);
      r.setAttribute('class', g.t ? 'gly' : 'pun');
      svg.appendChild(r);
      const sp = document.createElement('span');
      sp.className = 'lt'; sp.textContent = g.t ? g.p.toUpperCase() : g.p;
      row.appendChild(sp);
      if (g.t) {
        const tx = document.createElementNS(NS, 'text');
        tx.setAttribute('x', x + w / 2); tx.setAttribute('y', y + h + 13); tx.textContent = g.p.toUpperCase();
        svg.appendChild(tx);
        const v = g.p; (byVal[v] = byVal[v] || []).push({ r, sp, g });
        const on = () => hl(v, r, sp), off = () => unhl(v);
        r.addEventListener('mouseenter', on); r.addEventListener('mouseleave', off); r.addEventListener('click', on);
        sp.addEventListener('mouseenter', on); sp.addEventListener('mouseleave', off); sp.addEventListener('click', on);
      }
    });
  });
  reading.appendChild(row);
});
const detail = document.getElementById('detail');
function hl(v, r0, s0) {
  Object.keys(byVal).forEach(k => byVal[k].forEach(o => { o.r.classList.remove('hl', 'hl2'); o.sp.classList.remove('hl', 'hl2'); }));
  byVal[v].forEach(o => { o.r.classList.add('hl'); o.sp.classList.add('hl'); });
  r0.classList.add('hl2'); s0.classList.add('hl2');
  const toks = [...new Set(byVal[v].map(o => o.g.t))].join('  ');
  detail.innerHTML = `<div><span class="big">${v.toUpperCase()}</span> &nbsp; glyph <span class="mono" style="font-size:18px">${toks}</span> &nbsp; <span class="muted">${byVal[v].length}× on the note</span></div>` +
    byVal[v].map(o => `<img src="img/${o.g.img}" alt="">`).join('');
}
function unhl(v) {}
document.getElementById('tglLetters').addEventListener('change', e => photo.classList.toggle('noletters', !e.target.checked));
document.getElementById('tglBoxes').addEventListener('change', e => photo.classList.toggle('boxes', e.target.checked));

// ---------- encoder / decoder
const L2T = {};   // letter -> token (single letters only)
Object.entries(KEY).forEach(([t, v]) => { if (v.length === 1 && t !== 'ᴗ') L2T[v] = t; });
const T2L = Object.assign({}, KEY);
function encode(text) {
  const lines = text.toLowerCase().split('\n');
  return lines.map(line => line.split(/[^a-z]+/).filter(Boolean)
    .map(w => [...w].map(c => L2T[c] || ('[' + c + ']')).join(' ')).join(' | ')).join('\n');
}
function decode(tok) {
  return tok.split('\n').map(line => line.split('|').map(w => w.trim().split(/\s+/).filter(Boolean)
    .map(t => T2L[t] !== undefined ? T2L[t] : (/^\[[a-z]\]$/.test(t) ? t[1] : '?')).join('')).join(' ')).join('\n');
}
function norm(text) { return text.toLowerCase().split('\n').map(l => l.split(/[^a-z]+/).filter(Boolean).join(' ')).join('\n'); }
const encIn = document.getElementById('enc-in'), encImg = document.getElementById('enc-img'),
      encTok = document.getElementById('enc-tok'), encRt = document.getElementById('enc-rt');
function runEnc() {
  const text = encIn.value;
  encImg.innerHTML = '';
  text.split('\n').forEach((line, i) => {
    if (i) { const b = document.createElement('span'); b.className = 'br'; encImg.appendChild(b); }
    [...line.toLowerCase()].forEach(c => {
      if (c === ' ') { const s = document.createElement('span'); s.className = 'sp'; encImg.appendChild(s); return; }
      if (!/[a-z]/.test(c)) return;
      if (CANON[c]) { const im = document.createElement('img'); im.src = 'img/g/' + CANON[c] + '.jpg'; im.alt = c; im.title = c.toUpperCase() + ' = ' + L2T[c]; encImg.appendChild(im); }
      else { const x = document.createElement('span'); x.className = 'x'; x.textContent = c.toUpperCase(); x.title = 'not on the note'; encImg.appendChild(x); }
    });
  });
  const tok = encode(text);
  encTok.textContent = tok;
  const back = decode(tok), want = norm(text);
  encRt.innerHTML = back === want ? '<span class="ok">round trip OK:</span> decode(encode(text)) gives the text back'
                                  : '<span class="bad">round trip differs</span>';
}
encIn.addEventListener('input', runEnc); runEnc();
const decIn = document.getElementById('dec-in'), decOut = document.getElementById('dec-out');
const NOTE_TOKENS = document.getElementById('tokens').textContent;
function runDec() { decOut.textContent = decode(decIn.value); }
document.getElementById('dec-go').addEventListener('click', runDec);
document.getElementById('dec-note').addEventListener('click', () => { decIn.value = NOTE_TOKENS; runDec(); });
decIn.addEventListener('input', runDec);
decIn.value = NOTE_TOKENS.split('\n').slice(0, 3).join('\n'); runDec();
// self-test hook for headless checks
window.__selftest = () => {
  const s = 'banishing ritual morning night\nadd grounding element\nweekly spell work';
  return JSON.stringify({ rt: decode(encode(s)) === s, note: decode(NOTE_TOKENS) });
};
document.body.dataset.selftest = window.__selftest();
</script>
</body>
</html>
"""

out = (PAGE.replace("__T__", T)
       .replace("__C_AUTO__", cl("pb35hcy")).replace("__C_FAR__", cl("pb36v3s")).replace("__C_FIT__", cl("pb36wtl"))
       .replace("__C_PINE__", cl("pb39s4l")).replace("__C_TEX__", cl("pb3diyq")).replace("__C_BAJA__", cl("pb3h3tp"))
       .replace("__R1__", reading_txt).replace("__R2__", reading_txt2)
       .replace("__CHECK__", esc(check))
       .replace("__NW__", str(data["note"]["w"])).replace("__NH__", str(data["note"]["h"]))
       .replace("__STRIPS__", strips_html).replace("__TOKENS__", esc(token_text))
       .replace("__TABLEA__", tableA).replace("__TABLEB__", tableB)
       .replace("__DATA__", json.dumps(data, ensure_ascii=False))
       .replace("__CANON__", json.dumps(CANON)))
open(os.path.join(root, "index.html"), "w").write(out)
print("wrote index.html", len(out))
