#!/usr/bin/env python3
"""Build index.html for the "Drian" homemade-alphabet message (r/codes 1ahb9kh).

Reads original.png (the photo from the Reddit post) and reading_data.py (the
token-by-token reading), writes deskewed line strips to img/ and the report
to index.html.  Run from anywhere with a Python that has Pillow:
    python3 build_report.py
"""
import html
import os
import re
import sys
from collections import Counter, defaultdict

from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reading_data import BAND_TOP, LINES, SHEAR  # noqa: E402

XA, XB = 112, 648          # x range of the line strips (deskewed px)
ABOVE, BELOW = 8, 28       # strip spans BAND_TOP-ABOVE .. BAND_TOP+BELOW
IMG_SCALE = 4              # strips are saved at 4x
POST = "https://www.reddit.com/r/codes/comments/1ahb9kh/made_my_own_code_let_me_know_if_you_need_a/"
OP = "https://www.reddit.com/user/nyctophillicalex/"

# What each glyph looks like, and (my guess) which part of the Latin capital it keeps.
KEY = {
    "A": ("zigzag: a stroke up from the baseline, a short bar to the right, then up again",
          "probably A traced as left leg, crossbar, right leg"),
    "B": ("two small reversed-c hooks, one high and one low", "the two bowls of B, no stem"),
    "C": ("small “(” (or a dark crescent) at mid-height with a dot above and a dot below",
          "the left half of a ring"),
    "D": ("“)”: tall in REDDIT; small, with a dot above and below, in DECODE",
          "the bowl of D, no stem"),
    "E": ("short dash at mid-height", "E’s middle arm"),
    "F": ("compact “=” in the upper half", "F’s two arms"),
    "H": ("short dash joined to the left side of a vertical stroke (⊣)", "H’s crossbar and one stem"),
    "I": ("one dash on the top ruled line and one on the bottom ruled line",
          "the top and bottom bars of a serif I"),
    "L": ("dash on the bottom ruled line", "L’s foot"),
    "N": ("long diagonal “\\” down the full height", "N’s diagonal"),
    "O": ("four marks in a ring: “( · · )”, or four dots in a diamond", "a broken circle"),
    "P": ("one reversed-c hook, high", "P’s bowl, no stem"),
    "R": ("vertical stroke with a leg kicking down to the right from mid-height", "R’s stem and leg"),
    "S": ("small hook that drops into a long low stroke (ᒐ)", "no obvious source"),
    "T": ("dash on the top ruled line", "T’s top bar"),
    "U": ("small v at the bottom with a dot above each arm", "U’s base and the tops of its arms"),
    "V": ("check mark ✓", "a V with a long right arm"),
    "W": ("caret ∧", "W’s middle peak"),
    "Y": ("short diagonal “\\” in the upper half", "Y’s upper-left arm"),
}

ESC = html.escape


def deskew(im):
    w, h = im.size
    return im.transform((w, h), Image.AFFINE, (1, 0, 0, -SHEAR, 1, SHEAR * 130),
                        resample=Image.BICUBIC, fillcolor=255)


def make_images():
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    im = Image.open(os.path.join(HERE, "original.png")).convert("L")
    sh = deskew(im)
    for i, t in enumerate(BAND_TOP):
        y0 = int(round(t - ABOVE))
        c = sh.crop((XA, y0, XB, y0 + ABOVE + BELOW))
        c = ImageOps.autocontrast(c, cutoff=0.5)
        c = c.resize((c.width * IMG_SCALE, c.height * IMG_SCALE), Image.LANCZOS)
        c = c.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        c.save(os.path.join(HERE, "img", f"line{i + 1}.png"), optimize=True)
    # overview of the whole cipher block, deskewed, 2x
    c = ImageOps.autocontrast(sh.crop((XA, 440, XB, 566)), cutoff=0.5)
    c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save(
        os.path.join(HERE, "img", "deskewed.png"), optimize=True)
    # the legend / notes under the cipher, 2x, from the untouched photo
    c = ImageOps.autocontrast(im.crop((110, 572, 647, 712)), cutoff=0.5)
    c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save(
        os.path.join(HERE, "img", "legend.png"), optimize=True)


def cell(line, x0, x1, scale, pad, cls, label, title, letter=None):
    """A crop of img/lineN.png shown with CSS background offsets."""
    w = (x1 - x0 + 1 + 2 * pad) * scale
    h = (ABOVE + BELOW) * scale
    bx = -(x0 - pad - XA) * scale
    bw = (XB - XA) * scale
    data = f' data-l="{letter}"' if letter else ""
    return (f'<span class="c {cls}"{data} title="{ESC(title)}">'
            f'<span class="g" style="width:{w}px;height:{h}px;background-image:url(img/line{line}.png);'
            f'background-size:{bw}px auto;background-position:{bx}px 0"></span>'
            f'<span class="lab">{label}</span></span>')


def decipherment_html():
    out = []
    for li, toks in enumerate(LINES, 1):
        words, cur = [], []
        for k, x0, x1, v in toks:
            if k == "w":
                words.append(("word", cur))
                words.append(("sep", [(k, x0, x1, v)]))
                cur = []
            else:
                cur.append((k, x0, x1, v))
        if cur:
            words.append(("word", cur))
        parts = []
        for kind, ts in words:
            cells = []
            for k, x0, x1, v in ts:
                if k == "L":
                    cells.append(cell(li, x0, x1, 3, 2, "let", v, f"line {li}: {v}", v))
                elif k == "p":
                    cells.append(cell(li, x0, x1, 3, 2, "pun", ESC(v), f"line {li}: punctuation {v}"))
                elif k == "o":
                    odd = v != "o"
                    tip = ("letter gap (circle looks as heavy as a word gap)" if v == "θ" else
                           "letter gap (circle a little heavy; unclear)" if v == "θ?" else "letter gap")
                    cells.append(cell(li, x0, x1, 3, 1, "sep" + (" odd" if odd else ""),
                                      "·" if not odd else ("θ·" if v == "θ" else "·?"), tip))
                else:  # w
                    cells.append(cell(li, x0, x1, 3, 1, "sep wsep", "␣", "word gap"))
            parts.append(f'<span class="{"w" if kind == "word" else "ws"}">{"".join(cells)}</span>')
        out.append(f'<div class="dline"><span class="ln">{li}</span>{"".join(parts)}</div>')
    return "\n".join(out)


def key_html():
    occ = defaultdict(list)
    for li, toks in enumerate(LINES, 1):
        for k, x0, x1, v in toks:
            if k == "L":
                occ[v].append((li, x0, x1))
    rows = []
    for letter in sorted(occ):
        look, part = KEY[letter]
        thumbs = "".join(cell(li, x0, x1, 2, 2, "kthumb", "", f"line {li}", letter)
                         for li, x0, x1 in occ[letter])
        rows.append(f'<tr data-k="{letter}"><td class="L">{letter}</td><td class="occ">{thumbs}</td>'
                    f'<td class="n">{len(occ[letter])}</td><td>{ESC(look)}</td>'
                    f'<td class="muted">{ESC(part)}</td></tr>')
    return "\n".join(rows), occ


def plaintext():
    lines = []
    for toks in LINES:
        s = ""
        for k, x0, x1, v in toks:
            if k in "Lp":
                s += v
            elif k == "w":
                s += " "
        s = re.sub(r"\s+([,!])", r"\1", s)        # a comma drawn after the word gap
        s = re.sub(r",(?=\S)", ", ", s)
        lines.append(s.strip())
    return lines


def main():
    make_images()
    keyrows, occ = key_html()
    plain = plaintext()
    used = sorted(occ)
    missing = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c not in occ]
    nglyph = sum(1 for toks in LINES for t in toks if t[0] == "L")
    odd = [(li, v) for li, toks in enumerate(LINES, 1) for t in toks for v in [t[3]] if t[0] == "o" and v != "o"]
    page = TEMPLATE
    subs = {
        "%%POST%%": POST, "%%OP%%": OP,
        "%%PLAIN%%": "\n".join(ESC(p) for p in plain),
        "%%DECIPH%%": decipherment_html(),
        "%%KEYROWS%%": keyrows,
        "%%NUSED%%": str(len(used)),
        "%%USED%%": " ".join(used),
        "%%MISSING%%": " ".join(missing),
        "%%NGLYPH%%": str(nglyph),
        "%%NODD%%": str(len(odd)),
    }
    for a, b in subs.items():
        page = page.replace(a, b)
    assert "%%" not in page
    with open(os.path.join(HERE, "index.html"), "w") as f:
        f.write(page)
    print("plaintext:", " / ".join(plain))
    print("letters used:", len(used), "".join(used), "missing:", "".join(missing), "glyphs:", nglyph)


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>“Made my own code”: the Drian alphabet, deciphered</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#2f6b55;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --hl:#f4c542;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#7cc4a6;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018}}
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
code{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}
.answer{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:18px 22px;
  font:600 21px/1.6 var(--mono);letter-spacing:.05em;white-space:pre-line}
.twocol{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:24px;align-items:start}
@media (max-width:820px){.twocol{grid-template-columns:1fr}}
figure{margin:0}
figure img{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block;background:#fff}
figcaption{font-size:13px;color:var(--muted);margin-top:6px}
.stack>figure+figure{margin-top:18px}
/* decipherment */
.dline{display:flex;flex-wrap:wrap;align-items:flex-end;gap:12px 0;padding:14px 0 12px;border-bottom:1px solid var(--line)}
.dline .ln{width:26px;color:var(--muted);font-size:12px;align-self:center}
.w,.ws{display:inline-flex;align-items:flex-end}
.c{display:inline-flex;flex-direction:column;align-items:center}
.g{display:block;background-repeat:no-repeat;background-color:#fff;border-radius:3px;image-rendering:auto}
.c.let .g{outline:1px solid transparent}
.lab{font:700 16px var(--mono);color:var(--accent);height:22px;line-height:22px}
.sep .lab{font-weight:400;color:var(--muted);font-size:14px}
.sep .g{opacity:.85}
.sep.odd .lab{color:var(--warn);font-weight:700}
.wsep .lab{color:var(--blue)}
.pun .lab{color:#b0407a}
.c.hit .g{outline:3px solid var(--hl);outline-offset:-1px}
.c.hit .lab{background:var(--hl);color:#222;border-radius:3px;padding:0 3px}
.legendrow{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:var(--muted);margin:8px 0 0}
.legendrow b{font-family:var(--mono)}
/* key table */
table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}
th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
tr:last-child td{border-bottom:0}
tr[data-k]:hover{background:var(--soft);cursor:default}
td.L{font:700 20px var(--mono);color:var(--accent);width:44px;text-align:center}
td.occ{max-width:430px}
td.occ .c{margin:1px}
td.occ .lab{display:none}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;width:40px}
ol.steps li,ul.notes li{margin:7px 0}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin-top:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.card h3{margin:0 0 4px;font-size:14px}
.card p{margin:0;font-size:13.5px}
footer{max-width:1120px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}
</style>
</head>
<body>
<header>
<h1>“Made my own code”: the Drian alphabet, deciphered</h1>
<div class="sub">Source: <a href="%%POST%%">“Made my own code. Let me know if you need a cleaner version, as my hand writing is sloppy here!”</a>,
r/codes, posted 2 February 2024 by <a href="%%OP%%">u/nyctophillicalex</a> (photo from that post). The original poster (OP) confirmed in the thread that the message is in English.
The post is still flaired <i>Unsolved</i>, and no one in the thread posted a solution.</div>
<div class="status">Solved: one home-made glyph per letter, with marked letter and word gaps</div>
</header>
<main>

<section id="answer">
<h2>What it says</h2>
<div class="answer">%%PLAIN%%</div>
<p class="muted small">All five lines, one per row as written on the page: “Hi there Reddit, you can probably decode this pretty easily, but have fun with this one!”
The %%NGLYPH%% letter glyphs use %%NUSED%% different letters, and every glyph shape stands for the same letter each time it appears.</p>
</section>

<section id="page">
<h2>The page</h2>
<div class="twocol">
<figure><img src="original.png" alt="Notebook page headed DRIAN with five lines of small glyphs, a legend, and two blue stickers"><figcaption>The photo as posted (720×1280). The OP placed the blue stickers to hide the <i>alphabet key</i> and the <i>additional letter symbols</i>.</figcaption></figure>
<div class="stack">
<figure><img src="img/deskewed.png" alt="The five ciphertext lines, straightened"><figcaption>The ciphertext, sheared about 2° so the ruled lines run level. A glyph is only about 8 pixels tall in the photo, so every reading below was checked at 10–18× zoom.</figcaption></figure>
<figure><img src="img/legend.png" alt="Handwritten legend: o = space between letters, θ = space between words, letters unused, 21/26 English, 21/29 Spanish, 21/31 Drian"><figcaption>The visible legend: <b>o = space between letters</b>, <b>θ = space between words</b>, a row of <i>letters unused</i>, and “21/26 English · 21/29 Spanish · 21/31 Drian”. Further down the page: “‘Drian’ has 31 letters”.</figcaption></figure>
</div>
</div>
</section>

<section id="deciphered">
<h2>Glyph by glyph</h2>
<p>Each row is one line of the page, cut from the straightened photo. Under each glyph is its letter. The small circles between glyphs are the OP’s separators.
Hover over a glyph, or over a row of the key below, to light up every glyph that stands for the same letter.</p>
<div class="legendrow"><span><b>·</b> letter gap (plain o)</span><span><b style="color:var(--blue)">␣</b> word gap (θ)</span>
<span><b style="color:var(--warn)">θ·</b> / <b style="color:var(--warn)">·?</b> a gap inside a word whose circle looks as heavy as a word gap / slightly heavy (see notes)</span>
<span><b style="color:#b0407a">, !</b> ordinary punctuation</span></div>
<div id="dec">
%%DECIPH%%
</div>
</section>

<section id="key">
<h2>The key, rebuilt from the message</h2>
<p>The OP’s own alphabet key is under the blue sticker, so this table is rebuilt from the message alone. It covers the %%NUSED%% letters the message uses (%%USED%%). The rest of Drian’s 31 letters (English %%MISSING%%, the Spanish extras, and Drian’s own two) do not appear in the message.
Each row shows every occurrence, cut from the photo.</p>
<table>
<thead><tr><th>Letter</th><th>Every occurrence in the message</th><th class="n">n</th><th>What the glyph looks like</th><th>The part of the Latin capital it seems to keep (my reading)</th></tr></thead>
<tbody id="keybody">
%%KEYROWS%%
</tbody>
</table>
<div class="cards">
<div class="card"><h3>Pieces of Latin capitals</h3><p>Most glyphs are a fragment of the capital letter, placed against the ruled lines: T keeps its top bar, L its foot, E its middle arm, I both bars, F two upper arms, B two bowls, P one bowl, D the right half of a ring, C the left half, O the whole ring broken into four.</p></div>
<div class="card"><h3>Position matters</h3><p>The same dash means T on the top ruled line, E at mid-height, and L on the bottom line, and a pair of dashes reads as I (top and bottom) or F (close together, upper half). A short high diagonal is Y and a long full-height one is N. Without lined paper the script would be ambiguous.</p></div>
<div class="card"><h3>Separators do the hard part</h3><p>A small circle after every letter and a slashed circle after every word give each word’s length and letter-repeat pattern. That is why it falls to the usual word-pattern attack without the key.</p></div>
</div>
</section>

<section id="method">
<h2>How it was solved</h2>
<ol class="steps">
<li><b>Segment.</b> Following the legend, the glyphs between two circles form one letter, and the slashed circles mark word ends. Line 1 then reads as words of 1, 1, 5 and 6 letters, then 3.</li>
<li><b>First foothold.</b> The 5-letter word has the pattern <code>ABCDC</code> and starts with the same ⊣ glyph as the first word. The opening is <b>HI THERE</b> (the separator between H and I is drawn heavy, so it looks like two words). That gives T = top bar, H = ⊣, E = mid dash, R = stem-and-leg, I = two bars.</li>
<li><b>Double letter.</b> The next word is <code>R E ? ? I T</code> with a doubled “)”: <b>REDDIT</b>.</li>
<li><b>Short words.</b> With those letters, <code>T H I ?</code> (lines 3 and 5) is <b>THIS</b>, <code>? I T H</code> is <b>WITH</b>, <code>H ? ? E</code> is <b>HAVE</b>, and the line-1 word after REDDIT is <b>YOU</b> (Y = short high diagonal, O = broken ring, U = v with two dots).</li>
<li><b>Long words.</b> <code>? R E T T Y</code> → <b>PRETTY</b> (P = one hook). <code>P R O ? A ? L Y</code> → <b>PROBABLY</b> (B = two hooks, L = bottom bar). <code>E A S I L Y</code>, <code>B U T</code>, <code>F U N</code> (N = long diagonal), <code>C A N</code>, <code>O N E</code> and <code>D E C O D E</code> follow.</li>
<li><b>Check.</b> In the final reading no glyph shape stands for two letters, and every word is English. The sentence is the kind of greeting a poster would write for r/codes.</li>
</ol>
</section>

<section id="notes">
<h2>Notes and loose ends</h2>
<ul class="notes">
<li><b>Heavy circles inside words (%%NODD%% places).</b> At this resolution the two separators differ mainly in size and darkness, and the word-gap circles are the larger, darker ones. Two letter gaps look just as heavy: between H and I in <b>HI</b> (the heaviest circle on the page) and between H and I in <b>THIS</b> on line 5. A few more (inside PROBABLY, DECODE and EASILY) are somewhat heavy but unclear. The decoded words show they are letter gaps, whether the OP slipped or the photo blurs the difference.</li>
<li><b>Commas.</b> A “9”-shaped mark hanging below line 1 after REDDIT, and a short slanted stroke below line 3 after EASILY, are ordinary commas. The final mark is an ordinary “!”. No glyph in the alphabet is needed for them.</li>
<li><b>Two ways of writing D.</b> In REDDIT the D’s are tall “)” strokes. In DECODE they are small “)” strokes with a dot above and below, matching the dotted C and the dotted O around them. The second D in DECODE is the messiest glyph on the page (its “)” looks like a λ), but it sits between O and E, with dots at the top and bottom, where DECODE needs a D.</li>
<li><b>“21/26 English”.</b> The legend says 21 letters are used. The message as read uses %%NUSED%%: %%USED%%. Either the count belongs to an earlier draft of the message or it is a miscount. No glyph in the five lines is left over to make up the difference.</li>
<li><b>Letters unused.</b> The legend’s row of about ten unused glyphs (things like ∠, π, ⊥, ¬ and a hooked ʔ with a dot; the last one seems to be crossed out) never occurs in the message, which fits the reading. Without the hidden key, their letters can only be guessed (by the same logic ∠ might be Z and π might be M).</li>
<li><b>Resolution.</b> The OP offered a cleaner version, and another user asked for one, but none was posted. Every glyph here was read from the 720×1280 upload. No letter assignment rests on a single unclear glyph: 16 of the 19 letters occur two or more times, and the three that occur once (F, V, W) sit in words their neighbours fix (FUN, HAVE, WITH).</li>
</ul>
</section>

</main>
<footer>
Puzzle and photo: <a href="%%OP%%">u/nyctophillicalex</a>, <a href="%%POST%%">r/codes, 2 Feb 2024</a>.
The thread was read from the Arctic Shift Reddit archive. The report is built by <code>build_report.py</code> from <code>reading_data.py</code> (token-by-token reading with crop coordinates).
</footer>
<script>
(function(){
  function hit(l,on){document.querySelectorAll('.c[data-l="'+l+'"]').forEach(function(e){e.classList.toggle('hit',on)});}
  document.querySelectorAll('#dec .c.let').forEach(function(e){
    e.addEventListener('mouseenter',function(){hit(e.dataset.l,true)});
    e.addEventListener('mouseleave',function(){hit(e.dataset.l,false)});
  });
  document.querySelectorAll('#keybody tr').forEach(function(r){
    r.addEventListener('mouseenter',function(){hit(r.dataset.k,true)});
    r.addEventListener('mouseleave',function(){hit(r.dataset.k,false)});
  });
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
