#!/usr/bin/env python3
"""Build index.html (and results/) for r/Cipher 1yv2q3j, u/Sad-Sir-1901's
"I made my own Zodiac-style cipher".

Run with /opt/homebrew/bin/python3.11 (needs Pillow).
The transcription (one hand-checked box per sign) lives in work/glyphs.py.
Glyph pictures are CSS sprites cut from img/photo.jpg, so no crop files are needed.
"""
import html, json, os, sys
from collections import Counter, defaultdict
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "work"))
from glyphs import SIGNS, LINES, DIRECTION  # noqa: E402

SRC = os.path.join(HERE, "src", "reddit-1yv2q3j.png")
IMG = os.path.join(HERE, "img")
RES = os.path.join(HERE, "results")
os.makedirs(IMG, exist_ok=True)
os.makedirs(RES, exist_ok=True)

POST_URL = "https://www.reddit.com/r/Cipher/comments/1yv2q3j/i_made_my_own_zodiacstyle_cipher/"
AUTHOR = "u/Sad-Sir-1901"
AUTHOR_URL = "https://www.reddit.com/user/Sad-Sir-1901/"

GAPS = {1: {3, 6}}          # visible word gaps: after these 1-based positions
MASK = "N\u2217\u2217\u2217\u2217"  # how the slur in line 1 is written in running text

im = Image.open(SRC).convert("RGB")
W, H = im.size
im.save(os.path.join(IMG, "photo.jpg"), quality=92)
im.rotate(180).save(os.path.join(IMG, "photo-turned.jpg"), quality=85)

# ------------------------------------------------------------------ data
glyphs = []            # flat list in line / written order
for L, gl in LINES.items():
    for i, (lab, let, box) in enumerate(gl, 1):
        glyphs.append(dict(line=L, pos=i, sign=lab, letter=let, box=list(box)))

def reading(L):
    gl = [g for g in glyphs if g["line"] == L]
    return gl[::-1] if DIRECTION[L] == "rtl" else gl

sign_letter = {}
for g in glyphs:
    assert sign_letter.setdefault(g["sign"], g["letter"]) == g["letter"], g
assert set(sign_letter) <= set(SIGNS), set(sign_letter) - set(SIGNS)

sign_count = Counter(g["sign"] for g in glyphs)
letter_signs = defaultdict(list)
for s, n in sign_count.most_common():
    letter_signs[sign_letter[s]].append(s)
first_of = {}
for g in glyphs:
    first_of.setdefault(g["sign"], g)
# cleaner sample for a few signs (by line, pos)
for s, (L, p) in {"Λ": (4, 10), "Ǝ": (3, 8), "!": (4, 7), "▣": (2, 3)}.items():
    first_of[s] = next(g for g in glyphs if g["line"] == L and g["pos"] == p)

letters_used = sorted(l for l in letter_signs if l.isalpha())
letters_missing = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c not in letter_signs]
n_signs = len(glyphs)
n_letters = sum(1 for g in glyphs if g["letter"].isalpha())

def line_text(L, mask=False):
    out = []
    for g in reading(L):
        out.append(g["letter"])
    s = "".join(out)
    return s

PLAIN = {
    1: ("I AM THE " + MASK + " \u2605", "I AM THE NIGGA \u2605"),
    2: ("I LOVE TO PLAY VIDEO GAMES",) * 2,
    3: ("YOU CAN NEVER FIND",) * 2,
    4: ("THE ZODI(A)C HAHA",) * 2,
    5: ("I AM THE ZODIAC",) * 2,
}
for L in LINES:   # check the hand-spaced readings against the transcription
    want = PLAIN[L][1].replace(" ", "").replace("(A)", "")
    assert line_text(L) == want, (L, line_text(L), want)

# ------------------------------------------------------------------ results/
with open(os.path.join(RES, "transcription.txt"), "w") as f:
    f.write("# r/Cipher 1yv2q3j, u/Sad-Sir-1901, \"I made my own Zodiac-style cipher\"\n")
    f.write("# One Unicode look-alike per drawn sign, in the photo's own orientation.\n")
    f.write("# Lines 1-4 are written left to right; line 5 is written right to left.\n")
    f.write("# Spaces = visible word gaps (line 1 only).  Per-sign boxes: glyph_boxes.json\n\n")
    for L in LINES:
        gl = [g for g in glyphs if g["line"] == L]
        signs = "".join(g["sign"] + (" " if g["pos"] in GAPS.get(L, ()) else "") for g in gl)
        lets = "".join(g["letter"] + (" " if g["pos"] in GAPS.get(L, ()) else "") for g in gl)
        f.write(f"line {L} ({'left to right' if DIRECTION[L] == 'ltr' else 'RIGHT TO LEFT'}), as written:\n")
        f.write(f"  signs   : {signs}\n  letters : {lets}\n")
        if DIRECTION[L] == "rtl":
            f.write(f"  read    : {lets[::-1]}\n")
        f.write("\n")

with open(os.path.join(RES, "glyph_boxes.json"), "w") as f:
    json.dump({"image": "src/reddit-1yv2q3j.png", "size": [W, H], "box": "x0,y0,x1,y1",
               "direction": DIRECTION, "glyphs": glyphs}, f, ensure_ascii=False, indent=1)

with open(os.path.join(RES, "key.json"), "w") as f:
    json.dump({"sign_to_letter": {s: sign_letter[s] for s in sign_count},
               "letter_to_signs": {l: letter_signs[l] for l in sorted(letter_signs)},
               "sign_counts": dict(sign_count.most_common()),
               "sign_descriptions": {s: SIGNS[s] for s in sign_count},
               "letters_not_seen": letters_missing}, f, ensure_ascii=False, indent=1)

with open(os.path.join(RES, "plaintext.txt"), "w") as f:
    f.write("Decipherment (reading order; line 5 is written right to left):\n\n")
    for L in LINES:
        f.write(f"{L}  {PLAIN[L][0]}\n")
    f.write("\nLine 1's last word is a racial slur, masked here as " + MASK + ";\n"
            "transcription.txt gives the letter of every sign as drawn.\n"
            "The star at the end of line 1 matches no letter (a sign-off mark).\n"
            "Line 4 leaves out the A of ZODIAC; line 5 spells it in full.\n")

# ------------------------------------------------------------------ HTML helpers
esc = html.escape

def sprite(g, h_px=46, cls="sg", title=True):
    x0, y0, x1, y1 = g["box"]
    s = h_px / (y1 - y0)
    t = f' title="{esc(g["sign"])} = {esc(g["letter"])} (line {g["line"]}, sign {g["pos"]})"' if title else ""
    return (f'<span class="{cls}"{t} style="width:{(x1-x0)*s:.0f}px;height:{h_px}px;'
            f'background-size:{W*s:.1f}px auto;background-position:-{x0*s:.1f}px -{y0*s:.1f}px"></span>')

REG = (20, 360, 850, 778)            # region of the photo used for the visualizer stage
RW, RH = REG[2] - REG[0], REG[3] - REG[1]

def pct(v, total):
    return f"{v * 100 / total:.3f}%"

# ----- visualizer stage
boxes_html = []
for k, g in enumerate(glyphs):
    x0, y0, x1, y1 = g["box"]
    boxes_html.append(
        f'<div class="bx" data-k="{k}" data-sign="{esc(g["sign"])}" data-letter="{esc(g["letter"])}" '
        f'style="left:{pct(x0-REG[0], RW)};top:{pct(y0-REG[1], RH)};width:{pct(x1-x0, RW)};height:{pct(y1-y0, RH)}">'
        f'<span class="lab">{esc(g["letter"])}</span></div>')
stage = (f'<div class="stage" id="stage" style="aspect-ratio:{RW}/{RH}">'
         f'<img src="img/photo.jpg" alt="The posted sheet: five lines of blue hand-drawn signs" '
         f'style="width:{W*100/RW:.3f}%;left:-{REG[0]*100/RW:.3f}%;top:-{REG[1]*100/RH:.3f}%">'
         + "".join(boxes_html) + '</div>')

# ----- line strips
strips = []
for L in LINES:
    gl = [g for g in glyphs if g["line"] == L]
    def cells(seq):
        out = []
        for g in seq:
            gap = ' gap' if g["pos"] in GAPS.get(L, ()) else ''
            out.append(f'<span class="cell{gap}" data-sign="{esc(g["sign"])}">{sprite(g)}'
                       f'<i>{esc(g["sign"])}</i><b>{esc(g["letter"])}</b></span>')
        return "".join(out)
    if DIRECTION[L] == "ltr":
        strips.append(f'<div class="strip"><div class="ln">{L}</div><div class="cells">{cells(gl)}</div>'
                      f'<div class="rd">{esc(PLAIN[L][0])}</div></div>')
    else:
        strips.append(f'<div class="strip"><div class="ln">{L}</div><div class="cells">{cells(gl)}</div>'
                      f'<div class="rd muted">as written, left to right: '
                      f'{esc("".join(g["letter"] for g in gl))}</div></div>'
                      f'<div class="strip rtl"><div class="ln">5 ←</div><div class="cells">{cells(gl[::-1])}</div>'
                      f'<div class="rd">{esc(PLAIN[L][0])} <span class="muted">(same signs, right to left)</span></div></div>')

# ----- key table: letter -> signs
key_rows = []
for l in letters_used + ["★"]:
    cells_ = []
    for s in letter_signs[l]:
        cells_.append(f'<span class="ks" data-sign="{esc(s)}">{sprite(first_of[s], 40)}'
                      f'<i>{esc(s)}</i><em>×{sign_count[s]}</em></span>')
    tot = sum(sign_count[s] for s in letter_signs[l])
    key_rows.append(f'<tr><td class="L">{esc(l)}</td><td>{"".join(cells_)}</td>'
                    f'<td class="n">{len(letter_signs[l])}</td><td class="n">{tot}</td></tr>')

# ----- sign table: sign -> letter
sign_rows = []
for s in sorted(sign_count, key=lambda s: (sign_letter[s] == "★", sign_letter[s], -sign_count[s])):
    occ = ", ".join(f"{g['line']}.{g['pos']}" for g in glyphs if g["sign"] == s)
    sign_rows.append(f'<tr><td class="gn">{esc(s)}</td><td>{sprite(first_of[s], 36)}</td>'
                     f'<td class="L">{esc(sign_letter[s])}</td><td>{esc(SIGNS[s])}</td>'
                     f'<td class="small muted">{occ}</td></tr>')

# ----- shape classes for the "how" section
TURN180 = ["⅃", "⅄", "x", "Ǝ", "d", "7", "Ŧ", "Ⅎ", "!", "Ч", "V", "ʌ"]
SIDEWAYS = ["Ʒ", "工", "<", "U"]
MIRROR = ["Ↄ", "И", "3"]
FLIP = ["∂", "9"]
PLAINF = ["S", "M", "N", "E", "D", "C", "H", "Z", "∪", "ν", "Λ", "ɣ"]
SYMB = ["▲", "▼", "Δ", "□", "▣", "▮", "⊕", "ᗡ"]

def chips(lst):
    return " ".join(f'<span class="chip">{sprite(first_of[s], 30)}<b>{esc(sign_letter[s])}</b></span>' for s in lst)

transcription_txt = open(os.path.join(RES, "transcription.txt")).read()
dec_default = "\n".join(
    ("← " if DIRECTION[L] == "rtl" else "") +
    "".join(g["sign"] + (" " if g["pos"] in GAPS.get(L, ()) else "") for g in glyphs if g["line"] == L)
    for L in LINES)

js_data = json.dumps({
    "W": W, "H": H,
    "glyphs": glyphs,
    "signLetter": sign_letter,
    "letterSigns": {l: letter_signs[l] for l in letter_signs},
    "sample": {s: first_of[s]["box"] for s in sign_count},
    "desc": {s: SIGNS[s] for s in sign_count},
}, ensure_ascii=False)

palette = "".join(f'<button type="button" class="pb" data-s="{esc(s)}" title="{esc(SIGNS[s])} = {esc(sign_letter[s])}">'
                  f'{sprite(first_of[s], 28, title=False)}<i>{esc(s)}</i></button>'
                  for s in sorted(sign_count, key=lambda s: (sign_letter[s], -sign_count[s])))

answer_html = "<br>".join(
    f'<span class="an">{L}</span> {esc(PLAIN[L][0])}' + (' <span class="sic">(written right to left)</span>' if DIRECTION[L] == "rtl" else "")
    for L in LINES)

n_forms = len(sign_count)
a_forms = len(letter_signs["A"])

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>I made my own Zodiac-style cipher: deciphered</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#2d3a8c;--hi:#d62828;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --paper:#efe9dc;--pen:#26247a;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#9aa8ff;--hi:#ff6b6b;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1100px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}}
.sub{{color:var(--muted);font-size:14px}}
h2{{font-size:21px;margin:0 0 8px}}
h3{{font-size:16px;margin:18px 0 6px}}
section{{margin-top:40px}}
a{{color:var(--accent)}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}}
code,pre{{font-family:var(--mono);font-size:13px}}
code{{background:var(--soft);padding:1px 5px;border-radius:4px}}
pre{{background:var(--soft);padding:12px 14px;border-radius:8px;overflow:auto;line-height:1.5}}
nav.toc{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 18px;margin-top:18px;font-size:14px}}
nav.toc ol{{margin:4px 0;padding-left:20px;columns:2}}
.answer{{background:var(--paper);color:var(--pen);border-radius:10px;padding:20px 26px;font:600 21px/1.65 "Marker Felt","Comic Sans MS",ui-rounded,sans-serif;letter-spacing:.04em;margin-top:12px}}
.answer .an{{display:inline-block;width:26px;font:400 13px var(--mono);color:#8a8578;letter-spacing:0}}
.answer .sic{{font-weight:400;font-size:14px;letter-spacing:0;color:#6b6656}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin-top:12px}}
.sg{{display:inline-block;background-image:url(img/photo.jpg);background-repeat:no-repeat;vertical-align:middle;border-radius:3px}}
figure{{margin:12px 0}}
figure.photos{{display:flex;gap:14px;flex-wrap:wrap}}
figure.photos div{{flex:0 1 330px}}
figure.photos img{{width:100%;border-radius:6px;border:1px solid var(--line)}}
figcaption{{font-size:13px;color:var(--muted);margin-top:6px}}
/* visualizer */
.ctrl{{display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-size:14px;margin:8px 0}}
.ctrl label{{display:inline-flex;gap:5px;align-items:center;cursor:pointer}}
.stage{{position:relative;width:100%;overflow:hidden;border-radius:8px;border:1px solid var(--line);background:#ddd;transition:transform .6s}}
.stage img{{position:absolute;max-width:none}}
.stage.turned{{transform:rotate(180deg)}}
.stage.turned .lab{{transform:translateX(-50%) rotate(180deg)}}
.bx{{position:absolute;border:1.5px solid transparent;border-radius:3px;cursor:pointer}}
.stage.showbox .bx{{border-color:#d6282888}}
.bx:hover,.bx.hl{{border-color:var(--hi)!important;background:#d6282822}}
.bx .lab{{display:none;position:absolute;left:50%;top:-1.45em;transform:translateX(-50%);font:700 15px var(--mono);color:#b00000;background:#fffbe9e6;padding:0 3px;border-radius:3px;pointer-events:none}}
.stage.showlab .lab{{display:block}}
#tip{{min-height:1.6em;font-size:14px;margin-top:6px}}
.strip{{display:flex;align-items:flex-end;gap:10px;margin:10px 0;flex-wrap:wrap}}
.strip .ln{{width:34px;color:var(--muted);font:12px var(--mono);align-self:center}}
.strip .cells{{display:flex;flex-wrap:wrap;gap:3px;background:var(--paper);padding:6px 8px;border-radius:6px}}
.cell{{display:inline-flex;flex-direction:column;align-items:center;min-width:24px;cursor:pointer}}
.cell.gap{{margin-right:16px}}
.cell i{{font:normal 12px var(--mono);color:#7c7564}}
.cell b{{font:700 15px var(--mono);color:#1d2a80}}
.cell.hl{{outline:2px solid var(--hi);border-radius:4px}}
.strip .rd{{font:600 15px var(--mono);letter-spacing:.05em;align-self:center}}
.strip.rtl .cells{{background:#e6ecdf}}
table{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}}
th,td{{padding:6px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
td.L{{font:700 20px var(--mono);color:var(--accent);width:44px;text-align:center}}
td.gn{{font-family:var(--mono);font-size:18px;width:44px;text-align:center}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums;width:60px}}
tr.hl td{{background:#d6282814}}
.ks{{display:inline-flex;flex-direction:column;align-items:center;margin:2px 8px 2px 0;cursor:pointer;vertical-align:top}}
.ks i{{font:normal 12px var(--mono);color:var(--muted)}} .ks em{{font:normal 11px var(--mono);color:var(--muted)}}
.chip{{display:inline-flex;align-items:center;gap:3px;background:var(--paper);border-radius:5px;padding:2px 6px 2px 3px;margin:2px}}
.chip b{{font:700 13px var(--mono);color:#1d2a80}}
ol.steps li{{margin-bottom:8px}}
/* tools */
.tool{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin-top:12px}}
textarea,input[type=text]{{width:100%;font:16px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}}
#enc-out{{background:var(--paper);border-radius:6px;padding:10px;min-height:66px;margin-top:8px;display:flex;flex-wrap:wrap;gap:3px;align-items:flex-end}}
#enc-out .sp{{width:18px}}
#enc-out .x{{height:46px;min-width:24px;display:inline-flex;align-items:center;justify-content:center;color:#8a8578;border:1px dashed #8a8578;border-radius:3px;font:600 15px var(--mono);padding:0 3px}}
#enc-txt,#dec-out{{font:16px var(--mono);background:var(--soft);padding:8px 10px;border-radius:6px;margin-top:8px;white-space:pre-wrap;word-break:break-all;min-height:2.2em}}
.pal{{display:flex;flex-wrap:wrap;gap:3px;margin-top:8px}}
.pb{{display:inline-flex;flex-direction:column;align-items:center;background:var(--paper);border:1px solid var(--line);border-radius:4px;padding:2px 3px;cursor:pointer}}
.pb i{{font:normal 11px var(--mono);color:#6b6656}}
button.act{{font:14px inherit;padding:4px 10px;border-radius:5px;border:1px solid var(--line);background:var(--soft);color:var(--ink);cursor:pointer}}
footer{{max-width:1100px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}}
</style>
</head>
<body>
<header>
<h1>“I made my own Zodiac-style cipher”: deciphered</h1>
<div class="sub">r/Cipher post by <a href="{AUTHOR_URL}">{AUTHOR}</a> ·
<a href="{POST_URL}">reddit.com/r/Cipher/comments/1yv2q3j</a> · report written 2026-12-27</div>
<div class="status">Solved: a home-made look-alike alphabet with Zodiac-style homophones; read in the photo's own orientation</div>
<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#answer">What it says</a></li>
<li><a href="#post">The post</a></li>
<li><a href="#viz">Visualizer: the sheet, sign by sign</a></li>
<li><a href="#key">The key</a></li>
<li><a href="#signs">All {n_forms} signs</a></li>
<li><a href="#how">How it was read</a></li>
<li><a href="#transcription">Transcription</a></li>
<li><a href="#tools">Encoder / decoder</a></li>
<li><a href="#files">Files and credits</a></li>
</ol></nav>
</header>
<main>

<section id="answer">
<h2>1. What it says</h2>
<div class="answer">{answer_html}</div>
<p>Five lines, {n_signs} signs: {n_letters} letters plus a star at the end of line 1. Every letter has a sign that is
either its own shape turned upside down, on its side or mirrored, or a Zodiac-like solid or open shape (triangles for A,
boxes for O, a crossed circle inside R). Frequent letters get several signs: A has {a_forms}. Lines 1 to 4 are written left to
right as photographed; line 5 is written right to left. Line 4 leaves out the A of ZODIAC; line 5 spells it in full.</p>
<div class="note">Line 1 ends in a racial slur. The running text of this page writes it as <b>{MASK}</b>. The key, the
visualizer and the tools show the letter of every sign as it was drawn (N, I, G, G, A), because the decipherment has to be
checkable sign by sign.</div>
</section>

<section id="post">
<h2>2. The post</h2>
<p><a href="{AUTHOR_URL}">{AUTHOR}</a> posted one photo to r/Cipher under the title
<i>“I made my own Zodiac-style cipher”</i>, with the text: <i>“I made my own Zodiac-style cipher. 99% of people won’t be able
to read this without the key—can someone tell me what it actually says? 🔍🔐”</i>
(<a href="{POST_URL}">{POST_URL}</a>). The comments could not be checked: on 2026-12-27 Reddit refused automated reads, the
Arctic Shift archive answered “Technical difficulties” and PullPush had no copy of the thread, so this report works from the
photo alone.</p>
<figure class="photos">
<div><img src="img/photo.jpg" alt="Sheet as posted"><figcaption>As posted (864 × 1152). This is the orientation it was written in.</figcaption></div>
<div><img src="img/photo-turned.jpg" alt="Sheet turned 180 degrees"><figcaption>Turned 180°. The ⊥, ⅄, Ǝ, Ⅎ and ! signs now look right, but the plain M turns into W, C, D and E into mirror images and U into ∩, and lines 1–4 read backwards (DNIF REVEN NAC UOY), so turning the sheet over is a trap.</figcaption></div>
</figure>
</section>

<section id="viz">
<h2>3. Visualizer: the sheet, sign by sign</h2>
<p class="small muted">Hover or tap a sign on the photo, in the strips or in the key to light up every copy of it.</p>
<div class="ctrl">
<label><input type="checkbox" id="c-lab" checked> letters on the photo</label>
<label><input type="checkbox" id="c-box"> sign boxes</label>
<label><input type="checkbox" id="c-turn"> turn the sheet 180°</label>
<span class="muted small">pick a letter:</span>
<select id="c-letter"><option value="">(none)</option>{"".join(f'<option>{l}</option>' for l in letters_used)}<option value="★">★</option></select>
</div>
{stage}
<div id="tip" class="muted">&nbsp;</div>
<h3>Line by line</h3>
<p class="small muted">Each sign as drawn, its label (a Unicode look-alike) and its letter. Line 5 is shown twice: as written
on the sheet, and in reading order.</p>
{"".join(strips)}
</section>

<section id="key">
<h2>4. The key</h2>
<p>{len(letters_used)} letters appear. Not seen: {", ".join(letters_missing)}. Signs are listed most frequent first; the small
number is how often each sign occurs.</p>
<table><thead><tr><th>Letter</th><th>Signs (×count)</th><th class="n">forms</th><th class="n">uses</th></tr></thead>
<tbody>{"".join(key_rows)}</tbody></table>
<h3>The key in one line per letter (copyable)</h3>
<pre>{esc(chr(10).join(f"{l}: {' '.join(letter_signs[l])}" for l in letters_used + ['★']))}</pre>
</section>

<section id="signs">
<h2>5. All {n_forms} signs</h2>
<p class="small muted">Occurrences are given as line.position in writing order (line 5 positions count from the left edge of
the sheet, that is, from the end of the sentence).</p>
<table><thead><tr><th>Label</th><th>Sample</th><th>Letter</th><th>What it is</th><th>Where</th></tr></thead>
<tbody>{"".join(sign_rows)}</tbody></table>
</section>

<section id="how">
<h2>6. How it was read</h2>
<ol class="steps">
<li><b>Orientation.</b> At first sight the sheet looks upside down: ⊥, ⅄, Ǝ, Ⅎ and ! (an i with its dot at the bottom) are
all turned letters. Turning the photo fixes those but spoils the plain ones (M becomes W; C, D and E come out mirrored; U becomes ∩), and
lines 1–4 then read backwards. So the turned letters are part of the disguise, and the photo is read as posted.</li>
<li><b>Line 3 reads almost at sight.</b> <code>⅄□∪ↃΔNN</code> is Y-O-U-C-A-N-N: a turned Y, a box for O, U, a mirrored C and
a triangle for A. The rest follows: <code>Ǝ&lt;Ǝ⊕</code> = EVER (V lying on its side, R with a crossed-circle bowl like the
Zodiac's ⊕), <code>Ⅎ!ИD</code> = FIND. “YOU CAN NEVER FIND …”</li>
<li><b>Line 4</b> goes on <code>⅃ЧƎZ□9!C</code> = THE ZODIC, which is ZODIAC with the A left out (no gap on the sheet), then
<code>ЧΛHΛ</code> = HAHA, with a turned h (Ч) and a plain H both standing for H.</li>
<li><b>Line 5</b> read left to right is <code>C-A-I-D-O-Z-E-H-T-M-A-I</code>: “I AM THE ZODIAC” backwards. This line alone is
written right to left; its signs (U for C, Λ for A, the filled box for O, 9 for D) agree with lines 3–4.</li>
<li><b>Line 2</b> (21 signs) ends <code>∂▼MƎS</code>, which fits GAMES with a filled triangle for A and a top-to-bottom flipped
g (∂) for G. Before it, <code>ν!ᗡƎ▣</code> = VIDEO, and the start <code>!Ŧ▣ʌE⅃▣d7Vx</code> = I LOVE TO PLAY, with L as a
turned L (looking like a 7, once crossed), V turned (ʌ), P turned 180° (d), A turned (V) and Y turned (x). 21 letters for 21 signs.</li>
<li><b>Line 1</b> repeats “I AM THE” with new signs: ▲ for A, M on its side (Ʒ), H on its side (工), a rounded mirrored E (3).
Its last word uses the N of FIND (И), two Gs like the one in GAMES and another A form (ɣ): {MASK}. The final ★ matches no
letter; it sits where a signature or sign-off would go.</li>
<li><b>Check.</b> With {n_forms} sign forms for {len(letters_used)} letters, every sign but two keeps one reading across the
sheet. The two exceptions come from the turning trick itself: A turned upside down without its bar is a V, and V turned
upside down is a caret. So the caret is A in HAHA and ZODIAC but V in LOVE (labelled Λ and ʌ here), and the V shape is A in
PLAY but V in VIDEO (labelled V and ν). In each case only one reading makes a word.</li>
</ol>
<h3>What kinds of signs it uses</h3>
<p><b>Turned 180°:</b> {chips(TURN180)}</p>
<p><b>On its side:</b> {chips(SIDEWAYS)} <b>Mirrored:</b> {chips(MIRROR)} <b>Flipped top to bottom:</b> {chips(FLIP)}</p>
<p><b>Unchanged:</b> {chips(PLAINF)}</p>
<p><b>Shapes:</b> {chips(SYMB)} and the star {sprite(first_of["★"], 30)}</p>
<p>This is the same toolkit as the Zodiac Killer's 408-symbol cipher of 1969: ordinary letters drawn normally, backwards and
upside down, solid and open triangles and squares, and several symbols for common letters. The difference is that here every
disguised letter still looks like itself, so once the trick of turning the letters is seen the sheet reads without any
counting or key-finding. Strictly it is a homophonic substitution, but with almost no secrecy.</p>
</section>

<section id="transcription">
<h2>7. Transcription</h2>
<p class="small muted">One Unicode look-alike per drawn sign (labels are mine; the sheet has no fixed font). Spaces mark the two
word gaps visible in line 1; the other lines are written without gaps.</p>
<pre>{esc(transcription_txt)}</pre>
</section>

<section id="tools">
<h2>8. Encoder / decoder</h2>
<div class="tool">
<h3 style="margin-top:0">Encoder: write your own message in this alphabet</h3>
<input type="text" id="enc-in" value="MEET ME BY THE OLD OAK TREE" aria-label="Plaintext">
<div class="ctrl">
<label>homophones <select id="enc-mode"><option value="cycle">take turns</option><option value="random">random</option><option value="first">always the commonest</option></select></label>
<label><input type="checkbox" id="enc-rtl"> write right to left (like line 5)</label>
<button type="button" class="act" id="enc-again">shuffle again</button>
</div>
<div id="enc-out"></div>
<div id="enc-txt"></div>
<p class="small muted">Letters the sheet never uses ({", ".join(letters_missing)}) are shown in dashed boxes.</p>
</div>
<div class="tool">
<h3 style="margin-top:0">Decoder: signs to letters</h3>
<p class="small muted">Type or click signs. One line per line of the sheet; start a line with ← to read it right to left. Signs
that are not in the key decode as ?. Pre-filled with the whole sheet.</p>
<textarea id="dec-in" rows="5" aria-label="Signs">{esc(dec_default)}</textarea>
<div class="pal" id="pal">{palette}</div>
<div class="ctrl"><button type="button" class="act" id="dec-clear">clear</button><button type="button" class="act" id="dec-reset">reset to the sheet</button></div>
<div id="dec-out"></div>
</div>
</section>

<section id="files">
<h2>9. Files and credits</h2>
<ul>
<li>Cipher and photo: <a href="{AUTHOR_URL}">{AUTHOR}</a>, <a href="{POST_URL}">r/Cipher post 1yv2q3j</a>
(<a href="src/reddit-1yv2q3j.png">src/reddit-1yv2q3j.png</a>, the image as posted).</li>
<li>No solution from the thread could be retrieved (see <a href="#post">§2</a>); the reading here is this report's.</li>
<li><a href="results/plaintext.txt">results/plaintext.txt</a>: the decipherment line by line.</li>
<li><a href="results/transcription.txt">results/transcription.txt</a>: signs and letters per line, in writing order.</li>
<li><a href="results/key.json">results/key.json</a>: sign → letter, letter → signs, counts, descriptions.</li>
<li><a href="results/glyph_boxes.json">results/glyph_boxes.json</a>: the hand-checked box of every sign in the photo.</li>
<li><a href="work/glyphs.py">work/glyphs.py</a>: the transcription source; <a href="build_report.py">build_report.py</a>
rebuilds this page and <code>results/</code> (Python 3 + Pillow).</li>
</ul>
</section>
</main>
<footer>Report built 2026-12-27 by build_report.py. Sign images are cut on the fly from the posted photo.</footer>

<script>
const D = {js_data};
const MISSING = new Set({json.dumps(letters_missing)});
const stage = document.getElementById('stage');
const tip = document.getElementById('tip');
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
function sp(box, h) {{
  const [x0,y0,x1,y1] = box, s = h/(y1-y0);
  const e = document.createElement('span'); e.className = 'sg';
  e.style.cssText = `width:${{Math.round((x1-x0)*s)}}px;height:${{h}}px;background-size:${{(D.W*s).toFixed(1)}}px auto;background-position:-${{(x0*s).toFixed(1)}}px -${{(y0*s).toFixed(1)}}px`;
  return e;
}}
function highlight(pred, text) {{
  $$('.bx').forEach(b => b.classList.toggle('hl', pred(b.dataset.sign, b.dataset.letter)));
  $$('.cell').forEach(c => c.classList.toggle('hl', pred(c.dataset.sign, D.signLetter[c.dataset.sign])));
  $$('#key tr').forEach(r => {{ const l = r.querySelector('td.L'); r.classList.toggle('hl', !!l && pred(null, l.textContent)); }});
  tip.innerHTML = text || '&nbsp;';
}}
function bySign(s) {{
  const n = D.glyphs.filter(g => g.sign === s).length, l = D.signLetter[s];
  highlight(sg => sg === s, `<b>${{s}}</b> = <b>${{l}}</b> · ${{D.desc[s]}} · ${{n}}× on the sheet · other signs for ${{l}}: ${{D.letterSigns[l].filter(x => x !== s).join(' ') || 'none'}}`);
}}
function byLetter(l) {{
  if (!l) return highlight(() => false);
  const n = D.glyphs.filter(g => g.letter === l).length;
  highlight((s, L) => L === l, `<b>${{l}}</b>: ${{D.letterSigns[l].join(' ')}} · ${{n}} uses`);
}}
$$('.bx').forEach(b => {{ b.addEventListener('mouseenter', () => bySign(b.dataset.sign)); b.addEventListener('click', () => bySign(b.dataset.sign)); }});
$$('.cell,.ks').forEach(c => {{ c.addEventListener('mouseenter', () => bySign(c.dataset.sign)); c.addEventListener('click', () => bySign(c.dataset.sign)); }});
stage.addEventListener('mouseleave', () => byLetter($('#c-letter').value));
$('#c-letter').addEventListener('change', e => byLetter(e.target.value));
const syncCtl = () => {{ stage.classList.toggle('showlab', $('#c-lab').checked); stage.classList.toggle('showbox', $('#c-box').checked); stage.classList.toggle('turned', $('#c-turn').checked); }};
['#c-lab','#c-box','#c-turn'].forEach(id => $(id).addEventListener('change', syncCtl)); syncCtl();

// ---------- encoder
let counters = {{}};
function encode() {{
  const txt = $('#enc-in').value.toUpperCase(), mode = $('#enc-mode').value, rtl = $('#enc-rtl').checked;
  counters = {{}};
  const out = $('#enc-out'); out.innerHTML = '';
  const lines = txt.split('\\n'); const labels = [];
  for (const line of lines) {{
    let items = [];
    for (const ch of line) {{
      if (ch === ' ') {{ items.push({{space: true}}); continue; }}
      const opts = D.letterSigns[ch];
      if (!opts) {{ if (/[A-Z]/.test(ch)) items.push({{missing: ch}}); continue; }}
      let s;
      if (mode === 'first') s = opts[0];
      else if (mode === 'random') s = opts[Math.floor(Math.random()*opts.length)];
      else {{ const k = counters[ch] || 0; s = opts[k % opts.length]; counters[ch] = k + 1; }}
      items.push({{sign: s}});
    }}
    if (rtl) items.reverse();
    for (const it of items) {{
      if (it.space) {{ const e = document.createElement('span'); e.className = 'sp'; out.appendChild(e); }}
      else if (it.missing) {{ const e = document.createElement('span'); e.className = 'x'; e.textContent = it.missing.toLowerCase(); out.appendChild(e); }}
      else {{ const e = sp(D.sample[it.sign], 46); e.title = it.sign + ' = ' + D.signLetter[it.sign]; out.appendChild(e); }}
    }}
    labels.push((rtl ? '← ' : '') + items.map(it => it.space ? ' ' : it.missing ? '[' + it.missing + ']' : it.sign).join(''));
    out.appendChild(Object.assign(document.createElement('div'), {{style: 'flex-basis:100%;height:0'}}));
  }}
  $('#enc-txt').textContent = labels.join('\\n');
}}
['#enc-in','#enc-mode','#enc-rtl'].forEach(id => $(id).addEventListener('input', encode));
$('#enc-rtl').addEventListener('change', encode);
$('#enc-again').addEventListener('click', encode);
encode();

// ---------- decoder
const decDefault = $('#dec-in').value;
function decode() {{
  const res = $('#dec-in').value.split('\\n').map(line => {{
    let rtl = false; line = line.trim();
    if (line.startsWith('←')) {{ rtl = true; line = line.slice(1).trim(); }}
    let chars = [...line];
    if (rtl) chars.reverse();
    return chars.map(c => c === ' ' ? ' ' : (D.signLetter[c] || '?')).join('');
  }});
  $('#dec-out').textContent = res.join('\\n');
}}
$('#dec-in').addEventListener('input', decode);
$$('.pb').forEach(b => b.addEventListener('click', () => {{
  const t = $('#dec-in'), p = t.selectionStart ?? t.value.length;
  t.value = t.value.slice(0, p) + b.dataset.s + t.value.slice(t.selectionEnd ?? p);
  t.selectionStart = t.selectionEnd = p + b.dataset.s.length; t.focus(); decode();
}}));
$('#dec-clear').addEventListener('click', () => {{ $('#dec-in').value = ''; decode(); }});
$('#dec-reset').addEventListener('click', () => {{ $('#dec-in').value = decDefault; decode(); }});
decode();
</script>
</body>
</html>
"""
with open(os.path.join(HERE, "index.html"), "w") as f:
    f.write(page)
print("wrote index.html;", n_signs, "signs,", n_forms, "forms,", len(letters_used), "letters; missing", letters_missing)
