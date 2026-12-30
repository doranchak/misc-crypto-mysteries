#!/usr/bin/env python3
"""Build index.html for the seven-code page (r/codes l7rewf, u/nixrero).

Run from this folder:  python3 build_report.py
Inputs: transcription.json, img/*.jpg (made from source/3zam96nvm9e61.jpg).
"""
import html
import json

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
F = 1.4757  # display px (2212-wide frame used while measuring) -> source px

T = json.load(open("transcription.json", encoding="utf-8"))
SEC = {s["id"]: s for s in T["sections"]}
THREAD = T["source"]["thread"]


def esc(s):
    return html.escape(str(s))


# ---------------------------------------------------------------- line 7 data
CT7 = SEC[7]["transcription"].replace(" / ", " ").replace("#", "")
PT7 = "IF YOU DECODE THIS MESSAGE YOU WILL GET A REWARD"


def prog(s, start=1, step=1, dec=False):
    out, n = [], 0
    for c in s:
        if c in A:
            k = start + step * n
            out.append(A[(A.index(c) + (-k if dec else k)) % 26])
            n += 1
        else:
            out.append(c)
    return "".join(out)


rows7 = []
n = 0
for c, p in zip(CT7, PT7):
    if c == " ":
        rows7.append(None)
        continue
    n += 1
    used = (A.index(c) - A.index(p)) % 26
    want = n % 26
    rows7.append({"n": n, "c": c, "p": p, "used": used, "want": want,
                  "ideal": A[(A.index(p) + want) % 26], "slip": used != want})
SLIPS = sum(1 for r in rows7 if r and r["slip"])
NLET = sum(1 for r in rows7 if r)
ASWRITTEN = prog(CT7, dec=True)
IDEAL = prog(PT7)

# ---------------------------------------------------------------- line 3 glyph boxes (display x ranges)
S3_X0, S3_X1 = 500, 1495
GLYPHS3 = [
    # word, x0, x1, description, reading, confidence
    (1, 509, 557, "triangle (not on the line)", "A", "good"),
    (1, 560, 630, "H: two strokes joined by the line", "H", "good"),
    (2, 725, 781, "inverted triangle hanging from the line", "V", "good"),
    (2, 785, 802, "plain stroke crossing the line evenly", "I", "good"),
    (2, 836, 957, "box cluster: two strokes, top and bottom bars, step back up at the right", "R", "fits the word only"),
    (2, 958, 993, "step: up from the line, bar to the right", "T", "fits the word only"),
    (2, 994, 1030, "cup below the line", "U", "good"),
    (2, 1049, 1084, "triangle sitting on the line", "A", "good"),
    (2, 1084, 1097, "stroke, mostly below the line", "L", "fits the word"),
    (2, 1136, 1149, "stroke, mostly below the line", "L", "fits the word"),
    (2, 1152, 1188, "square wave: box up, box down", "Y", "fits the word only"),
    (3, 1264, 1303, "triangle sitting on the line", "A", "good"),
    (3, 1308, 1333, "tall oval crossing the line", "?", "open (O? D?)"),
    (3, 1333, 1393, "arch whose legs run below the line", "?", "open (N? M?)"),
    (3, 1403, 1448, "stem, top bar to the right, bottom bar to the left", "?", "open (J? S?)"),
    (3, 1452, 1490, "cup below the line, right arm rising", "U", "probably the same cup as in word 2"),
]

# ---------------------------------------------------------------- page overlay
PAGE = (560, 250, 3080, 2120)
DISP_BOX = {1: (480, 235, 1760, 300), 2: (500, 340, 900, 400), 3: (500, 445, 1495, 530),
            4: (500, 545, 1720, 640), 5: (500, 680, 1880, 945), 6: (470, 955, 2010, 1015),
            7: (500, 1045, 1650, 1385)}
STATUS = {1: ("solved", "solved in the thread"), 2: ("solved", "solved in the thread"),
          3: ("part", "first two words read"), 4: ("open", "unsolved"), 5: ("open", "unsolved"),
          6: ("open", "unsolved"), 7: ("solved", "solved here")}


def pct_box(b):
    x0, y0, x1, y1 = [v * F for v in b]
    W, H = PAGE[2] - PAGE[0], PAGE[3] - PAGE[1]
    return ((x0 - PAGE[0]) / W * 100, (y0 - PAGE[1]) / H * 100,
            (x1 - x0) / W * 100, (y1 - y0) / H * 100)


overlay = []
for k, b in DISP_BOX.items():
    l, t, w, h = pct_box(b)
    st = STATUS[k][0]
    overlay.append(f'<a class="sec {st}" href="#line{k}" style="left:{l:.2f}%;top:{t:.2f}%;width:{w:.2f}%;height:{h:.2f}%" '
                   f'title="Line {k}: {esc(STATUS[k][1])}"><span>{k}</span></a>')

g3 = []
for i, (w, x0, x1, d, r, conf) in enumerate(GLYPHS3):
    l = (x0 - S3_X0) / (S3_X1 - S3_X0) * 100
    wd = (x1 - x0) / (S3_X1 - S3_X0) * 100
    g3.append(f'<div class="gb" data-i="{i}" style="left:{l:.2f}%;width:{wd:.2f}%;top:4%;height:92%"></div>')

g3cells = []
for i, (w, x0, x1, d, r, conf) in enumerate(GLYPHS3):
    if i and GLYPHS3[i - 1][0] != w:
        g3cells.append('<span class="gap"></span>')
    cls = "cell" + (" q" if r == "?" else "") + (" weak" if "only" in conf else "")
    g3cells.append(f'<span class="{cls}" data-i="{i}"><b>{esc(r)}</b></span>')

g3rows = "".join(
    f'<tr><td class="num">{w}</td><td>{esc(d)}</td><td class="g">{esc(r)}</td><td class="small">{esc(conf)}</td></tr>'
    for (w, x0, x1, d, r, conf) in GLYPHS3)

# line 7 cells
cells7 = []
for r in rows7:
    if r is None:
        cells7.append('<span class="gap"></span>')
        continue
    cls = "cell slip" if r["slip"] else "cell"
    cells7.append(f'<span class="{cls}" data-n="{r["n"]}"><span class="c">{r["c"]}</span>'
                  f'<span class="p">{r["p"]}</span><span class="h">{r["used"]}</span></span>')

t7rows = "".join(
    f'<tr class="{"slip" if r["slip"] else ""}"><td class="num">{r["n"]}</td><td class="g">{r["p"]}</td>'
    f'<td class="num">{r["want"]}</td><td class="g">{r["ideal"]}</td><td class="g">{r["c"]}</td>'
    f'<td class="num">{r["used"]}</td><td>{"slip" if r["slip"] else ""}</td></tr>'
    for r in rows7 if r)

# line 5 table
rc = SEC[5]["rung_counts_by_row"]
t5 = "".join(f'<tr><td class="num">{i + 1}</td><td class="mono">{" · ".join(str(x) for x in row)}</td></tr>'
             for i, row in enumerate(rc))

# line 4 table
t4 = []
for gi, grp in enumerate(SEC[4]["transcription_shapes"], 1):
    t4.append(f'<tr><td class="num">{gi}</td><td>{esc("; ".join(" ".join(s) for s in grp))}</td><td class="num">{len(grp)}</td></tr>')
t4 = "".join(t4)

DATA_JS = json.dumps({"rows7": [r for r in rows7 if r], "glyphs3": [list(g) for g in GLYPHS3]})

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>“First person to crack them gets an award”: seven codes on one page</title>
<style>
  :root {{
    --bg:#fafaf8; --fg:#1d1d1b; --muted:#666662; --line:#dcdcd4; --card:#fff;
    --accent:#0b6e4f; --accent-bg:#e3f3ec; --warn:#a4400f; --warn-bg:#fbeadf;
    --part:#8a6d00; --part-bg:#fbf3d0; --hl:#c2185b;
    --mono: Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#17181a; --fg:#e8e8e3; --muted:#9c9c94; --line:#333537; --card:#1f2022;
      --accent:#5fd1a2; --accent-bg:#173326; --warn:#f0a070; --warn-bg:#3a2416;
      --part:#e8c95a; --part-bg:#352d10; --hl:#f06292; }}
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
  main{{max-width:1080px;margin:0 auto;padding:32px 20px 80px}}
  h1{{font-size:1.6rem;margin:0 0 4px;line-height:1.25}}
  h2{{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}}
  h3{{font-size:1rem;margin:22px 0 6px}}
  p{{margin:8px 0}} .sub{{color:var(--muted);margin-bottom:18px}}
  code,.mono{{font-family:var(--mono);font-size:.9em}}
  a{{color:var(--accent)}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}}
  .status{{background:var(--accent-bg);border-color:var(--accent)}}
  .big{{font-size:1.12rem;font-weight:650;line-height:1.45}}
  .label{{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}}
  table{{border-collapse:collapse;font-size:.9rem}}
  th,td{{border-bottom:1px solid var(--line);padding:4px 10px;text-align:left;vertical-align:top}}
  th{{color:var(--muted);font-weight:600}}
  td.num,th.num{{text-align:right;font-variant-numeric:tabular-nums;font-family:var(--mono);white-space:nowrap}}
  td.g{{font-family:var(--mono);font-size:1.05rem;text-align:center}}
  tr.slip td{{background:var(--warn-bg)}}
  .tblwrap{{overflow-x:auto}}
  ul,ol{{margin:6px 0 6px 22px;padding:0}} li{{margin:4px 0}}
  .small{{font-size:.88rem;color:var(--muted)}}
  .toc{{columns:2;column-gap:28px}} .toc li{{break-inside:avoid}}
  @media (max-width:700px){{.toc{{columns:1}}}}
  details{{margin:8px 0}} summary{{cursor:pointer;color:var(--muted);font-size:.9rem}}
  img.shot{{border:1px solid var(--line);border-radius:6px;display:block;max-width:100%;height:auto}}
  .pill{{display:inline-block;font-size:.75rem;padding:1px 8px;border-radius:10px;border:1px solid;margin-left:6px;vertical-align:2px}}
  .pill.solved{{color:var(--accent);background:var(--accent-bg)}}
  .pill.part{{color:var(--part);background:var(--part-bg)}}
  .pill.open{{color:var(--warn);background:var(--warn-bg)}}
  .res td:first-child{{white-space:nowrap}}
  .pt{{font-family:var(--mono);font-weight:650;letter-spacing:.03em}}
  /* page overlay */
  .pagewrap{{position:relative;max-width:820px}}
  .pagewrap img{{display:block;width:100%;height:auto;border-radius:6px;border:1px solid var(--line)}}
  .sec{{position:absolute;border:2px solid;border-radius:5px;text-decoration:none}}
  .sec span{{position:absolute;left:-26px;top:50%;transform:translateY(-50%);font:700 13px/20px system-ui;width:20px;text-align:center;border-radius:50%;color:#fff}}
  .sec.solved{{border-color:#0b6e4f}} .sec.solved span{{background:#0b6e4f}}
  .sec.part{{border-color:#b08a00}} .sec.part span{{background:#b08a00}}
  .sec.open{{border-color:#c0501a;border-style:dashed}} .sec.open span{{background:#c0501a}}
  .sec:hover{{background:rgba(194,24,91,.08)}}
  /* glyph strip */
  .stripwrap{{position:relative;border:1px solid var(--line);border-radius:6px;overflow:hidden}}
  .stripwrap img{{display:block;width:100%;height:auto}}
  .gb{{position:absolute;border-radius:3px;cursor:pointer}}
  .gb:hover{{outline:1px dashed var(--hl)}}
  .gb.on{{outline:3px solid var(--hl);background:rgba(194,24,91,.12)}}
  .cells{{display:flex;flex-wrap:wrap;gap:3px;margin:10px 0 4px;align-items:flex-end}}
  .cell{{font-family:var(--mono);border:1px solid var(--line);border-radius:5px;min-width:2.1em;text-align:center;cursor:pointer;padding:2px 4px;background:var(--card)}}
  .cell b{{font-size:1.05rem}}
  .cell.q{{color:var(--muted);border-style:dashed}}
  .cell.weak{{border-style:dotted}}
  .cell .c,.cell .p,.cell .h{{display:block}}
  .cell .c{{font-size:.8rem;color:var(--muted)}}
  .cell .p{{font-size:1.05rem;font-weight:650}}
  .cell .h{{font-size:.68rem;color:var(--muted)}}
  .cell.slip{{background:var(--warn-bg);border-color:var(--warn)}}
  .cell.on{{outline:3px solid var(--hl)}}
  .gap{{width:12px}}
  .readout{{font-family:var(--mono);font-size:.86rem;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--card);min-height:3.2em}}
  /* tool */
  .row{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0}}
  input[type=number],textarea,select{{font-family:var(--mono);font-size:.85rem;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:6px 8px}}
  input[type=number]{{width:6em}}
  textarea{{width:100%;min-height:64px;resize:vertical}}
  pre.out{{font-family:var(--mono);font-size:.85rem;line-height:1.6;white-space:pre-wrap;word-break:break-all;margin:0;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:8px 10px;min-height:2.5em}}
  .btn{{font:inherit;font-size:.88rem;padding:4px 12px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;cursor:pointer}}
  .btn:hover{{border-color:var(--accent)}}
</style>
</head>
<body>
<main>
<h1>“First person to crack them gets an award”: seven codes on one page</h1>
<p class="sub">r/codes, 29 January 2021, posted by <a href="https://www.reddit.com/user/nixrero">u/nixrero</a>:
<a href="{esc(THREAD)}">“Imma go for a while, but first person to crack them gets an award”</a>.
One photographed sheet of squared paper holds seven short messages, each in a different code.</p>

<div class="card status">
  <div class="label">Result</div>
  <p class="big">Line 7, the line about the award, is a <b>progressive Caesar</b> in English (shift the n-th letter back by n):
  <span class="pt">IF YOU DECODE THIS MESSAGE YOU WILL GET A REWARD</span>.</p>
  <p>The writer slipped while counting: {SLIPS} of the {NLET} letters are off by a step or so (table below), which is
  probably why no one cracked it in the thread. Lines 1 and 2 (Catalan) were solved in the thread by
  <a href="https://www.reddit.com/user/-genghiscohen">u/-genghiscohen</a>, and OP confirmed them.
  Line 3 probably begins <span class="pt">AH, VIRTUALLY</span>; its third word, and lines 4–6, are still unsolved.</p>
</div>

<h2 id="toc">Contents</h2>
<ol class="toc">
  <li><a href="#page">The page</a></li>
  <li><a href="#summary">Summary of all seven lines</a></li>
  <li><a href="#line7">Line 7: progressive Caesar (solved here)</a></li>
  <li><a href="#line1">Line 1: words written backwards</a></li>
  <li><a href="#line2">Line 2: Caesar +1</a></li>
  <li><a href="#line3">Line 3: glyphs on a line (partly read)</a></li>
  <li><a href="#line4">Line 4: slashed shapes (unsolved)</a></li>
  <li><a href="#line5">Line 5: ladders (unsolved)</a></li>
  <li><a href="#line6">Line 6: C-pairs (unsolved)</a></li>
  <li><a href="#tool">Encoder / decoder</a></li>
  <li><a href="#tried">What was tried</a></li>
  <li><a href="#files">Files</a></li>
  <li><a href="#sources">Sources and credits</a></li>
</ol>

<h2 id="page">1. The page</h2>
<p>Dashes in the left margin split the sheet into seven blocks. Click a numbered box to jump to that line.
Green = solved, gold = partly read, dashed orange = unsolved.</p>
<div class="pagewrap">
  <img src="img/page.jpg" alt="Squared notebook page in purple ink: two lines of capital letters, a line of joined glyphs, a line of slashed circles, squares and triangles, four rows of ladder-like tallies, a row of letter pairs all starting with C, and three lines of capital letters">
  {''.join(overlay)}
</div>
<p class="small">Original photo: <a href="source/3zam96nvm9e61.jpg">source/3zam96nvm9e61.jpg</a> (3264 × 2448), from
<a href="{esc(T['source']['image_url'])}">i.redd.it/3zam96nvm9e61.jpg</a>.</p>

<h2 id="summary">2. Summary of all seven lines</h2>
<div class="tblwrap"><table class="res">
<tr><th>Line</th><th>On the page</th><th>Method</th><th>Plaintext</th><th>Status</th></tr>
<tr><td><a href="#line1">1</a></td><td class="mono">{esc(SEC[1]['transcription'])}</td><td>each word written backwards</td>
  <td class="pt">NATURALMENT, ARA ESCRIURÉ DIFERENTS CODIS.</td><td><span class="pill solved">solved</span> u/-genghiscohen</td></tr>
<tr><td><a href="#line2">2</a></td><td class="mono">{esc(SEC[2]['transcription'])}</td><td>Caesar +1</td>
  <td class="pt">COM ESTÀS?</td><td><span class="pill solved">solved</span> u/-genghiscohen</td></tr>
<tr><td><a href="#line3">3</a></td><td>16 glyphs strung on a line (2 + 9 + 5)</td><td>letter-like glyphs</td>
  <td class="pt">AH, VIRTUALLY A???U</td><td><span class="pill part">partly read</span></td></tr>
<tr><td><a href="#line4">4</a></td><td>13 slashed circles, squares, triangles, octagon, hexagon</td><td>?</td><td>—</td><td><span class="pill open">unsolved</span></td></tr>
<tr><td><a href="#line5">5</a></td><td>24 ladders with 1–13 rungs</td><td>?</td><td>—</td><td><span class="pill open">unsolved</span></td></tr>
<tr><td><a href="#line6">6</a></td><td class="mono">{esc(SEC[6]['transcription'])}</td><td>?</td><td>—</td><td><span class="pill open">unsolved</span></td></tr>
<tr><td><a href="#line7">7</a></td><td class="mono">{esc(SEC[7]['transcription'].replace(' / ', ' '))}</td><td>progressive Caesar, shift n</td>
  <td class="pt">IF YOU DECODE THIS MESSAGE YOU WILL GET A REWARD</td><td><span class="pill solved">solved here</span></td></tr>
</table></div>
<p class="small">Translations: line 1 “Naturally, now I’ll write different codes.” Line 2 “How are you?” (The thread rendered
line 2 as “with these”, but <i>com estàs?</i> is “how are you?”.) Line 7 is in English, presumably for the r/codes readers,
and matches the post title.</p>

<h2 id="line7">3. Line 7: progressive Caesar <span class="pill solved">solved here</span></h2>
<img class="shot" src="img/line7.jpg" alt="Three lines of capital letters: JH ASZ JLKXNP F (scribble) XZG, CVJKTAZ ULS W (scribble) J (scribble) NO, KJZ I AOH (scribble) LDQ">
<p><b>Transcription</b> (<code>#</code> = a letter the writer scribbled out):</p>
<pre class="out">{esc(SEC[7]['transcription'])}</pre>
<p><b>Method.</b> Drop the three scribbled-out letters and number the remaining letters 1, 2, 3, … (spaces don’t count).
The n-th letter was shifted <b>forward by n</b> (mod 26), so you decrypt by shifting it back by n. This is the
Trithemius-style progressive Caesar with a first shift of 1 and a step of 1. Decrypted exactly as written:</p>
<pre class="out">{esc(ASWRITTEN)}</pre>
<p>The words are clear even with the slips: <span class="pt">IF YOU DECODE THIS MESSAGE YOU WILL GET A REWARD</span>.
Re-enciphering that sentence correctly and comparing it with the page shows where the writer lost count:</p>
<pre class="out">ideal   : {esc(IDEAL)}
on page : {esc(CT7)}</pre>
<h3>Letter by letter</h3>
<p class="small">Top: letter on the page; middle: plaintext; bottom: the shift the writer actually used. Orange = slip. Click a cell.</p>
<div class="cells" id="cells7">{''.join(cells7)}</div>
<div class="readout" id="read7">Click a letter.</div>
<h3>Where the count slipped</h3>
<ul>
  <li><b>Letter 3</b> (Y): shifted 2 instead of 3, giving A instead of B.</li>
  <li><b>Letters 13–15</b> (H I S of THIS): the writer scribbled out a letter here and then wrote X Z G (shifts 16, 17, 14)
  where U W H (13, 14, 15) belong. The count is right again by letter 16.</li>
  <li><b>Letters 18–25</b> (…SSAGE YOU): one step behind. Shift 17 was used twice, for the E and the first S of MESSAGE.</li>
  <li><b>Letter 26</b> (W of WILL): shift 26 ≡ 0, so W stays W. The W has extra strokes, probably a V corrected to W. The count is right from here.</li>
  <li><b>Letters 33–36</b> (A, R E W): one step ahead. A letter after the H is scribbled out, and the last three letters L D Q follow the rule again.</li>
</ul>
<p>So {NLET - SLIPS} of {NLET} letters follow the rule exactly. Every slip is a counting error of one to three steps,
not a different key.</p>
<details><summary>Full table ({NLET} rows)</summary>
<div class="tblwrap"><table>
<tr><th class="num">n</th><th>plain</th><th class="num">should shift</th><th>should be</th><th>on page</th><th class="num">shift used</th><th></th></tr>
{t7rows}
</table></div></details>
<h3>How it was found</h3>
<p>Line 7 has a lot of J, Z and K, and no Catalan or English monoalphabetic solution made sense. A search over
Vigenère, Beaufort and variant keys taken from 30,000 Catalan words, plus every progressive shift (start 0–25, step −13…13),
was scored with quadgram statistics from Catalan and English subtitles. The top English hit was start 1, step 1:
<code>IF XOU DECODE …</code>, and the rest followed from the table above.</p>

<h2 id="line1">4. Line 1: each word written backwards <span class="pill solved">solved in the thread</span></h2>
<img class="shot" src="img/line1.jpg" alt="Handwritten line TNEMLARUTAN, ARA ÉRUIRCSE STNEREFID SIDOC.">
<pre class="out">{esc(SEC[1]['transcription'])}
NATURALMENT, ARA ESCRIURÉ DIFERENTS CODIS.</pre>
<p>Each word is reversed in place and the word order is kept. The accent of <i>escriuré</i> is carried onto the reversed
<b>É</b> at the start of ÉRUIRCSE. Catalan for “Naturally, now I’ll write different codes.” Solved by u/-genghiscohen;
OP replied “Yes”.</p>

<h2 id="line2">5. Line 2: Caesar +1 <span class="pill solved">solved in the thread</span></h2>
<img class="shot" style="max-width:420px" src="img/line2.jpg" alt="Handwritten DPN FTUBT?">
<pre class="out">DPN FTUBT?   →  shift each letter back by 1  →  COM ESTAS?</pre>
<p>Catalan <i>Com estàs?</i>, “How are you?”. Solved by u/-genghiscohen.</p>

<h2 id="line3">6. Line 3: glyphs on a line <span class="pill part">partly read</span></h2>
<p>Sixteen glyphs in three words (2 + 9 + 5). In words 2 and 3 they hang from, sit on or cross one connecting stroke.
Click a glyph to see its description and reading.</p>
<div class="stripwrap"><img src="img/line3.jpg" alt="A row of joined glyphs: triangle and H; inverted triangle, strokes, boxes, a step, a cup, a triangle, two strokes and a square wave; triangle, tall oval, arch, flagged stem, cup">{''.join(g3)}</div>
<div class="cells" id="cells3">{''.join(g3cells)}</div>
<div class="readout" id="read3">Click a glyph.</div>
<h3>Why AH, VIRTUALLY</h3>
<ul>
  <li>Six glyphs look like the letters they stand for in this reading: the triangle (A, three times), H, the hanging inverted
  triangle (V), the evenly crossing stroke (I) and the cup (U).</li>
  <li>Word 2 has nine glyphs, and its 7th, 8th and 9th repeat word 1’s and word 3’s triangle and two identical strokes.
  Of the English and Catalan words from a subtitle corpus, <b>VIRTUALLY</b> is the only common 9-letter word with this
  pattern that also starts with V-I and has U-A in the middle. Its LL falls on the two identical strokes.</li>
  <li>The other five glyphs of word 2 (the box cluster, the step and the square wave) don’t look like R, T and Y, so the
  alphabet is not just stylised capitals. The reading rests on the pattern plus the six look-alike glyphs.</li>
</ul>
<h3>Word 3 is open</h3>
<p>Word 3 reads <span class="pt">A ? ? ? U</span>, if its final cup is the same glyph as the U in word 2. The only English word of that
shape is <b>ADIEU</b>. It would suit a post that begins “Imma go for a while” (“Ah, virtually adieu”), but its middle glyphs,
a tall oval, an arch and a stem with flags, look nothing like D, I and E, and its I would clash with the plain stroke
used for I in VIRTUALLY. A plain look-alike reading gives A-O-N-J/S-U, which is not a word. Treat ADIEU as a guess.</p>
<details><summary>Glyph table</summary>
<div class="tblwrap"><table><tr><th class="num">word</th><th>glyph</th><th>reading</th><th>confidence</th></tr>{g3rows}</table></div></details>

<h2 id="line4">7. Line 4: slashed shapes <span class="pill open">unsolved</span></h2>
<img class="shot" src="img/line4.jpg" alt="Circles, squares, triangles, an octagon and a hexagon, each crossed by a rising slash, at different heights and sizes">
<p>Thirteen outlines, each crossed by a slash rising to the right, in five groups. The shape varies, and so do the size
(large or small) and the height (high, middle or low). The slash always runs through the middle of the shape (corner to
corner on the squares), so it seems to carry no information.</p>
<div class="tblwrap"><table><tr><th class="num">group</th><th>shapes (shape, size, height)</th><th class="num">n</th></tr>{t4}</table></div>
<p>Notes: group 1 reads X-Y-X (the 1st and 3rd circles match), and group 4 is a single small low triangle. That one-letter
word would be A or I in English, or a/i/o/e in Catalan. If the triangle stands for A, as in line 3, groups 2 and 3 would
end and begin with A. Thirteen symbols are far too few to pin down a shape × size × height alphabet.</p>

<h2 id="line5">8. Line 5: ladders <span class="pill open">unsolved</span></h2>
<img class="shot" src="img/line5.jpg" alt="Four rows of ladder-like tallies: vertical rungs between a top and a bottom bar, from one to thirteen rungs each">
<p>Twenty-four ladders in four rows (a 25th, in row 4, is scribbled out). Each has a top bar, a bottom bar and 1–13 rungs.
A few rungs stop short or poke through a bar, but this looks like sloppiness rather than code. Rung counts, read from
zoomed crops (the long ladders may be off by one):</p>
<div class="tblwrap"><table><tr><th class="num">row</th><th>rungs per ladder</th></tr>{t5}</table></div>
<p>Counts never go past 13, so a plain A=1…Z=26 count can’t spell English or Catalan, where N–Z are common.
Tested and rejected:
A1Z26; Z=1; two-row folds (A/N = 1, A/Z = 1); running sums from every starting letter; rows as words; and a free
cryptogram solve (24 symbols give many equally good answers). Possibly the ladders give word lengths of another text, or need a key OP kept.</p>

<h2 id="line6">9. Line 6: C-pairs <span class="pill open">unsolved</span></h2>
<img class="shot" src="img/line6.jpg" alt="Letter pairs CN CD CN CC CC CI CR CFCL CXCHCFCICD">
<pre class="out">{esc(SEC[6]['transcription'])}</pre>
<p>Fourteen pairs, all starting with C. The second letters N D N C C I R F L X H F I D use nine letters. If each pair were one
letter, the spacing would give six or seven one-letter words in a row, so a pair is probably not a letter.
Tested and rejected: every Caesar and affine shift of the second letters (grouped three ways); C as a
Vigenère, Beaufort or variant key letter; sums, differences, products and concatenations of the two letter values;
progressive shifts over the second letters or all 28 letters; Roman numerals; element symbols (Cc, Ci, Cx, Ch don’t exist).</p>
<p class="small">Curiosity: all nine distinct pairs are ISO 3166 country codes (CN China, CD DR Congo, CC Cocos Islands,
CI Côte d’Ivoire, CR Costa Rica, CF Central African Republic, CL Chile, CX Christmas Island, CH Switzerland). But 19 of
the 26 possible C-pairs are country codes, so this happens by chance about 6% of the time. No reading came out of capitals,
names or dialling codes.</p>

<h2 id="tool">10. Encoder / decoder</h2>
<div class="card">
  <div class="row">
    <label>Method <select id="m">
      <option value="prog">Progressive Caesar (line 7)</option>
      <option value="caesar">Caesar (line 2)</option>
      <option value="revw">Reverse each word (line 1)</option>
    </select></label>
    <label>first shift <input type="number" id="k0" value="1"></label>
    <label>step <input type="number" id="k1" value="1"></label>
    <label>Caesar shift <input type="number" id="kc" value="1"></label>
  </div>
  <textarea id="inp">{esc(CT7)}</textarea>
  <div class="row"><button class="btn" id="dec">Decrypt</button><button class="btn" id="enc">Encrypt</button>
    <button class="btn" data-load="7">Load line 7</button><button class="btn" data-load="2">Load line 2</button><button class="btn" data-load="1">Load line 1</button></div>
  <pre class="out" id="out"></pre>
  <p class="small">Progressive Caesar: the n-th letter (n = 0, 1, 2 …, spaces and punctuation skipped) is shifted by
  first + step·n. Line 7 uses first = 1, step = 1.</p>
</div>

<h2 id="tried">11. What was tried</h2>
<ul>
  <li><b>Line 7</b>: Caesar, Atbash, QWERTY shifts (±1, ±2), a Catalan and English monoalphabetic annealer (blots kept as
  unknowns, or dropped), Vigenère/Beaufort/variant with 30,000 Catalan keywords, and progressive shifts. The progressive
  shift won (see above).</li>
  <li><b>Line 3</b>: pattern search of word 2 (repeat at positions 7–8, shared first letter with words 1 and 3) over
  Catalan and English subtitle vocabularies, then checked for look-alike glyphs.</li>
  <li><b>Line 4</b>: shape positions and sizes measured from the ink (connected components); sides-as-numbers and
  shape × height grids checked by hand.</li>
  <li><b>Lines 5–6</b>: see the lists in their sections.</li>
  <li>Thread history: only the first two lines were ever solved. OP’s later posts contain no follow-up.</li>
</ul>

<h2 id="files">12. Files</h2>
<ul>
  <li><a href="transcription.json">transcription.json</a>: every line transcribed, with boxes in source-pixel coordinates.</li>
  <li><a href="solve.py">solve.py</a>: verifies lines 1, 2 and 7 and prints the line-7 slip table.</li>
  <li><a href="build_report.py">build_report.py</a>: builds this page.</li>
  <li><a href="work/">work/</a>: analysis scripts (n-gram builders, annealers, key searches, pattern search, ink measurements).</li>
  <li><a href="source/3zam96nvm9e61.jpg">source/3zam96nvm9e61.jpg</a>: the original photo.</li>
</ul>

<h2 id="sources">13. Sources and credits</h2>
<ul>
  <li>Thread: <a href="{esc(THREAD)}">{esc(THREAD)}</a> (u/nixrero, 29 Jan 2021).</li>
  <li>Lines 1–2 solved by <a href="https://www.reddit.com/user/-genghiscohen">u/-genghiscohen</a> in the thread; OP confirmed.</li>
  <li>Comments retrieved through the PullPush archive (<a href="https://api.pullpush.io/">api.pullpush.io</a>).</li>
  <li>Language statistics: OPUS OpenSubtitles v2018 Catalan and English monolingual text
  (<a href="https://opus.nlpl.eu/OpenSubtitles/corpus/version/OpenSubtitles">opus.nlpl.eu</a>; P. Lison and J. Tiedemann, LREC 2016), and
  <a href="https://github.com/hermitdave/FrequencyWords">hermitdave/FrequencyWords</a> (Catalan 50k list).</li>
</ul>
</main>
<script>
const D = {DATA_JS};
const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
// line 7 cells
const r7 = document.getElementById('read7');
document.querySelectorAll('#cells7 .cell').forEach(el => el.addEventListener('click', () => {{
  document.querySelectorAll('#cells7 .cell').forEach(e => e.classList.remove('on'));
  el.classList.add('on');
  const r = D.rows7[+el.dataset.n - 1];
  r7.textContent = `Letter ${{r.n}}: page ${{r.c}} − ${{r.used}} = ${{r.p}}. ` +
    (r.slip ? `The rule wants shift ${{r.want}} (${{r.p}} → ${{r.ideal}}), so this is a slip of ${{((r.used - r.want + 39) % 26) - 13}}.`
            : `Shift ${{r.want}} = its position mod 26, as the rule says.`);
}}));
// line 3 glyphs
const r3 = document.getElementById('read3');
function pick3(i) {{
  document.querySelectorAll('#cells3 .cell, .gb').forEach(e => e.classList.toggle('on', +e.dataset.i === i));
  const g = D.glyphs3[i];
  r3.textContent = `Word ${{g[0]}}: ${{g[3]}} → ${{g[4]}}  (${{g[5]}})`;
}}
document.querySelectorAll('#cells3 .cell, .gb').forEach(el => el.addEventListener('click', () => pick3(+el.dataset.i)));
// tool
const LINES = {{1: {json.dumps(SEC[1]['transcription'], ensure_ascii=False)}, 2: {json.dumps(SEC[2]['transcription'])}, 7: {json.dumps(CT7)}}};
const $ = id => document.getElementById(id);
function norm(c) {{ return c.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toUpperCase(); }}
function run(dec) {{
  const m = $('m').value, s = $('inp').value;
  let out = '';
  if (m === 'revw') {{
    out = s.split(/(\\s+)/).map(w => {{ const mt = w.match(/^(\\W*)(.*?)(\\W*)$/u); return mt ? mt[1] + [...mt[2]].reverse().join('') + mt[3] : w; }}).join('');
  }} else {{
    const k0 = +$('k0').value || 0, k1 = +$('k1').value || 0, kc = +$('kc').value || 0;
    let n = 0;
    for (const ch of s) {{
      const u = norm(ch);
      if (u.length === 1 && A.includes(u)) {{
        const k = m === 'prog' ? k0 + k1 * n : kc;
        out += A[(((A.indexOf(u) + (dec ? -k : k)) % 26) + 26) % 26];
        n++;
      }} else out += ch;
    }}
  }}
  $('out').textContent = out;
}}
$('dec').onclick = () => run(true);
$('enc').onclick = () => run(false);
document.querySelectorAll('[data-load]').forEach(b => b.onclick = () => {{
  const k = b.dataset.load; $('inp').value = LINES[k];
  $('m').value = k === '7' ? 'prog' : k === '2' ? 'caesar' : 'revw';
  run(true);
}});
run(true);
</script>
</body>
</html>
"""

open("index.html", "w", encoding="utf-8").write(HTML)
print("wrote index.html", len(HTML), "bytes;", SLIPS, "slips of", NLET)
