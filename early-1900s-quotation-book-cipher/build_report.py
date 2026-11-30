#!/usr/bin/env python3
"""Build index.html for the early-1900s quotation-notebook cipher.

The reading below is the glyph-by-glyph transcription, written with the
plaintext letter that each glyph stands for (the key is one glyph per
letter, so this loses nothing).  "/" marks the word dot the writer puts
after almost every word, "—" a written dash.  The page re-draws every
line from this data, so what you see under each photo crop is exactly
what is recorded here.

Run from this folder:  /opt/homebrew/bin/python3.11 build_report.py
"""
import html
from collections import Counter

REDDIT = "https://www.reddit.com/r/ciphers/comments/1y8uzaf/help_deciphering_entry_in_early_20th_century/"
OP = "https://www.reddit.com/user/peacoatlapdance69/"

# ---------------------------------------------------------------- glyphs
# Hand-drawn approximations of the notebook's symbols (viewBox 0 0 W 44).
G = {
    "A": (32, '<ellipse cx="16" cy="22" rx="8.5" ry="14"/><path d="M7.5 22H24.5"/>'),
    "B": (32, '<path d="M6 8L26 36M26 8L6 36"/>'),
    "C": (32, '<path d="M16 7V37M5 18H27"/>'),
    "D": (32, '<path d="M16 8L27 36H5Z"/>'),
    "E": (32, '<path d="M7 23H25"/>'),
    "F": (32, '<path d="M7 17H25M7 28H25"/>'),
    "G": (32, '<rect x="7" y="11" width="18" height="24"/>'),
    "H": (32, '<ellipse cx="16" cy="22" rx="7" ry="13"/>'),
    "I": (20, '<path d="M11 7L9.5 37"/>'),
    "J": (32, '<path d="M6 8L16 36L26 8"/>'),
    "K": (32, '<path d="M6 37L16 8L26 37"/>'),
    "L": (32, '<path d="M7 7L26 37M16.5 21.5L6 37"/>'),
    "M": (36, '<path d="M8 7L6.5 37M18 7L16.5 37M28 7L26.5 37"/>'),
    "N": (28, '<path d="M9 7L7.5 37M19 7L17.5 37"/>'),
    "O": (32, '<path d="M13 8L10 37M23 8L20 37M5 17H28M4 28H27"/>'),
    "P": (32, '<path d="M4 11Q16 9 28 10M11 11L10 36M21 10L22.5 36"/>'),
    "Q": (32, '<path d="M23 31A12 12 0 1 1 27 20"/><path d="M15 31C9 27 11 16 17 16C23 16 23 26 16 26"/>'),
    "R": (32, '<path d="M5 22H27"/><circle cx="16" cy="12.5" r="1.9" class="dot"/><circle cx="16" cy="31.5" r="1.9" class="dot"/>'),
    "S": (32, '<path d="M4 37L13 9H27.5V37M13 9L15.5 36L27 10"/>'),
    "T": (32, '<path d="M6 7V37M26 7V37M6 7L26 37M26 7L6 37"/>'),
    "U": (32, '<path d="M6 37V17Q6 7 16 7Q26 7 26 17V37"/>'),
    "V": (32, '<path d="M27 30C23 39 8 39 8 31C8 24 22 19 22 12C22 6 12 6 12 12C12 19 24 30 28 37"/>'),
    "W": (32, '<path d="M16 7V37M5 13L27 31M27 13L5 31M4 22H28"/>'),
    "Y": (40, '<path d="M4 9L20 36M20 9L4 36M14 9L30 36M30 9L14 36"/>'),
    "—": (44, '<path d="M4 23H40"/>'),
}
NOTE = {
    "A": "looks like θ", "B": "a cross", "C": "a plus sign", "D": "Greek delta Δ",
    "E": "a dash", "F": "an equals sign", "G": "a square", "H": "a narrow 0",
    "I": "1 stroke", "J": "a V (seen once)", "K": "a caret Λ", "L": "Greek lambda λ",
    "M": "3 strokes", "N": "2 strokes", "O": "a hash #", "P": "Greek pi π",
    "Q": "an @-like loop (seen once)", "R": "a division sign ÷", "S": "a slanted box with a V inside",
    "T": "a bow-tie ⋈", "U": "an arch ∩", "V": "an &-like loop", "W": "an asterisk",
    "Y": "a doubled X",
}


def glyph_svg(ch, h=30):
    w, _ = G[ch]
    return (f'<svg class="g" width="{w * h / 44:.1f}" height="{h}" viewBox="0 0 {w} 44" aria-label="{ch}">'
            f'<use href="#g-{ch}"/></svg>')


def render_line(text, h=30):
    """Re-draw a transcribed line: letters -> glyphs, '/' -> word dot, '—' -> dash."""
    out = []
    for word in text.split(" "):
        parts = []
        for ch in word:
            if ch == "/":
                parts.append('<span class="dot">.</span>')
            elif ch in G:
                parts.append(glyph_svg(ch, h))
            else:
                parts.append(html.escape(ch))
        out.append('<span class="w">' + "".join(parts) + "</span>")
    return '<div class="glyphs">' + "".join(out) + "</div>"


def plain(text):
    return text.replace("/", "").replace("  ", " ").strip()


# ---------------------------------------------------------------- reading
# (photo crop, transcription, comment)
QUOTE = [
    ("quote-1", "LET/ MAN/ AND/ WOMAN/ COME/ TOGETHER/ IN", ""),
    ("quote-2", "FREQUENT/ AND/ INTIMATE/ ASSOCIATION/", "“in / frequent” is split across the line break."),
    ("quote-3", "AND/ STRONG/ FEELINGS/ SPRING/ UP/ UNAWAR", "The line runs into the page edge after UNAWAR; no -ES is written."),
]
HEADING = ("heading", "THE/ MISSING RUBIES/", "Preceded by “Chap X.” in ordinary handwriting.")
POEM1 = [
    ("poem1-0", "WHATS IN A KISS", "Title (no apostrophe symbol)."),
    ("poem1-1", "IN/ KISSES/ LIGHTLY/ GIVEN/ NAUGHT/ BUT THIS/", ""),
    ("poem1-2", "A/ MOMENTARY/ THRILL/ WHEN/ LIPS/ MEET/ LIPS/", ""),
    ("poem1-3", "SWEET/ AS/ THE/ NECTAR/ THAT/ THE/ WILD/ BEE/ SIPS/", ""),
    ("poem1-4", "FROM/ FRAGRANT/ CHALICES/ BUT/ SOON/ FORGOTTEN —", ""),
    ("poem1-5", "JUST/ THIS/ AND/ NOTHING/ MORE/ IS/ IN/ A KISS/ — THIS —",
     "“THIS —” at the far right is the turnover of the line above: “…but soon forgotten — this,” "
     "written below because the column ran out of room."),
]
POEM2 = [
    ("poem2-0", "WHATS/ IN/ A/ KISS/", "Title."),
    ("poem2-1", "AH/ WHEN/ FOR/ LOVE/ THE/ KISS/ IS/ GIVEN/ THIS/", "The printed versions have “Oh, when…”; the notebook has AH."),
    ("poem2-2", "TRUTH/ PURITY/ ABIDING/ TRUST/ — THE/ SEAL —", ""),
    ("poem2-3", "OF/ LOYALTY/ TO/ LOVE/ COME/ WOE/ COME/ WEAL", ""),
    ("poem2-4", "UNSPOKEN/ PROMISE/ OF/ A/ SOULS/ ALLEGIANCE/ THIS", ""),
    ("poem2-5", "ALL/ THIS/ AND/ MORE/ AH/ MORE/ IS/ IN/ A/ KISS/", ""),
]

ALL = QUOTE + [HEADING] + POEM1 + POEM2
counts = Counter(ch for _, t, _ in ALL for ch in t if ch.isalpha())
total = sum(counts.values())
# the poem1-5 turnover is part of line 4; drop the leading dash for the plaintext
assert set(counts) <= set(G), set(counts) - set(G)


def line_rows(rows, label_fmt):
    out = []
    for i, (img, text, note) in enumerate(rows):
        lab = label_fmt(i)
        out.append(f'''<div class="line">
<div class="lab">{lab}</div>
<div class="body">
<img src="images/{img}.jpg" alt="Photo of {lab}" loading="lazy">
{render_line(text)}
<div class="pt">{html.escape(plain(text))}</div>
{f'<div class="cm">{html.escape(note)}</div>' if note else ''}
</div></div>''')
    return "\n".join(out)


key_rows = []
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    if ch in G:
        key_rows.append(f'<tr><td class="L">{ch}</td><td class="gl">{glyph_svg(ch, 34)}</td>'
                        f'<td class="n">{counts[ch]}</td><td>{html.escape(NOTE[ch])}</td></tr>')
    else:
        key_rows.append(f'<tr class="unseen"><td class="L">{ch}</td><td class="gl">–</td><td class="n">0</td>'
                        f'<td>not used on this page</td></tr>')
half = 13
key_table_a = "\n".join(key_rows[:half])
key_table_b = "\n".join(key_rows[half:])

symbols = "\n".join(f'<symbol id="g-{ch}" viewBox="0 0 {w} 44">{body}</symbol>' for ch, (w, body) in G.items())
glyph_widths = "{" + ",".join(f'"{ch}":{w}' for ch, (w, _) in G.items()) + "}"

PAGE = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cipher page in an early-1900s quotation notebook: deciphered</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#7a4b1c;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --paper:#efe2c8;--pencil:#2b2a28;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#e0b27a;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;
  --paper:#2a251d;--pencil:#e9dfcc}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1100px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}}
.sub{{color:var(--muted);font-size:14px}}
h2{{font-size:21px;margin:0 0 8px}}
h3{{font-size:16px;margin:22px 0 6px}}
section{{margin-top:40px}}
a{{color:var(--blue)}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
.answers{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}}
.ans{{background:var(--paper);border-radius:10px;padding:16px 20px;color:var(--pencil)}}
.ans .tag{{font:600 12px var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--accent);margin-bottom:6px}}
.ans blockquote{{margin:0;font:16px/1.6 Georgia,"Times New Roman",serif;white-space:pre-line}}
.ans .src{{margin-top:10px;font-size:13px;color:var(--muted)}}
.sic{{color:var(--warn);font-style:italic}}
.twocol{{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:24px;align-items:start}}
@media (max-width:860px){{.twocol{{grid-template-columns:1fr}}}}
figure{{margin:0}}
.photo img{{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}}
.photo figcaption{{font-size:13px;color:var(--muted);margin-top:6px}}
table{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}}
th,td{{padding:4px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
tr:last-child td{{border-bottom:0}}
td.L{{font:700 18px var(--mono);color:var(--accent);width:40px;text-align:center}}
td.gl{{width:64px;color:var(--pencil)}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums;width:50px}}
tr.unseen td{{color:var(--muted)}}
.keys{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
@media (max-width:760px){{.keys{{grid-template-columns:1fr}}}}
svg.g{{stroke:currentColor;fill:none;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round;vertical-align:bottom;overflow:visible}}
svg.g .dot{{fill:currentColor;stroke:none}}
.line{{display:grid;grid-template-columns:70px minmax(0,1fr);gap:12px;padding:14px 0;border-bottom:1px solid var(--line)}}
.line .lab{{color:var(--muted);font-size:12px;padding-top:4px}}
.line img{{width:100%;height:auto;border-radius:5px;display:block}}
.glyphs{{display:flex;flex-wrap:wrap;gap:4px 0;align-items:flex-end;margin-top:8px;color:var(--pencil);background:var(--paper);border-radius:6px;padding:6px 10px}}
.glyphs .w{{display:inline-flex;align-items:flex-end;margin-right:12px}}
.glyphs .dot{{font:700 20px/1 Georgia,serif;margin-left:1px}}
.pt{{font:600 15px var(--mono);letter-spacing:.08em;color:var(--accent);margin-top:6px}}
.cm{{font-size:13px;color:var(--muted);margin-top:3px}}
ul.notes li{{margin:6px 0}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}}
.cmp{{width:100%}} .cmp td{{vertical-align:top;font-size:14px}}
.cmp td:first-child{{width:48%}}
del{{background:#f8d7d7;color:#8a1c1c;text-decoration:line-through}} ins{{background:#d9f2df;color:#1f6b35;text-decoration:none}}
@media (prefers-color-scheme:dark){{del{{background:#4a2020;color:#f2b8b8}} ins{{background:#1f3d29;color:#a9e2b9}}}}
#enc-in{{width:100%;font:16px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);text-transform:uppercase}}
#enc-out{{background:var(--paper);color:var(--pencil);border-radius:10px;padding:14px;margin-top:10px;min-height:70px;display:flex;flex-wrap:wrap;align-items:flex-end;gap:6px 0}}
#enc-out .w{{display:inline-flex;align-items:flex-end;margin-right:14px}}
#enc-out .x{{display:inline-flex;align-items:center;justify-content:center;height:38px;min-width:22px;border:1px dashed currentColor;border-radius:3px;font:600 14px var(--mono);opacity:.6;padding:0 3px}}
footer{{max-width:1100px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}}
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
{symbols}
</defs></svg>
<header>
<h1>Cipher page in an early-1900s quotation notebook: deciphered</h1>
<div class="sub">Source: <a href="{REDDIT}">“Help deciphering entry in early 20th century…”</a>, r/ciphers,
posted by <a href="{OP}">u/peacoatlapdance69</a>. Photo from that post. The poster says the notebook is a book of quotations,
dated to at least 1906 by financial entries on earlier pages, and that this is its last page.</div>
<div class="status">Solved: one invented symbol per letter (simple substitution); both texts found in print</div>
</header>
<main>

<section id="answer">
<h2>What it says</h2>
<p>The page holds two quotations, copied out in the notebook's secret alphabet. Both were found in print, so the reading can be checked word for word.</p>
<div class="answers">
<div class="ans">
<div class="tag">Top three lines + “Chap X.” line</div>
<blockquote>Let man and woman come together in frequent and intimate association, and strong feelings spring up unawar<span class="sic">[es]</span>.

Chap X. The Missing Rubies.</blockquote>
<div class="src">From <b>Sarah Doudney, <i>The Missing Rubies</i>, Chapter X, “Love's Young Dream”</b>, serialized in <i>The Argosy</i> (London), vol. 43, June 1887, p. 488.
The printed sentence is “Let <b>a</b> man and woman come together…”. The line under the quotation is its citation: OP's guess was right that “Chap X.” names a chapter of a book.</div>
</div>
<div class="ans">
<div class="tag">Sideways columns, first block</div>
<blockquote>What's in a kiss?
In kisses lightly given, naught but this:
A momentary thrill when lips meet lips,
Sweet as the nectar that the wild bee sips
From fragrant chalices, but soon forgotten — this —
Just this and nothing more is in a kiss.</blockquote>
</div>
<div class="ans">
<div class="tag">Sideways columns, second block</div>
<blockquote>What's in a kiss?
Ah, when for love the kiss is given, this:
Truth, purity, abiding trust — the seal —
Of loyalty to love, come woe, come weal,
Unspoken promise of a soul's allegiance, this,
All this and more, ah more, is in a kiss.</blockquote>
<div class="src">The two blocks are the two stanzas of <b>“What's in a Kiss?”</b>. Burton Stevenson's <i>Home Book of Quotations</i> (1934 and later editions)
credits the poem to <b>Marion Phelps</b>. The punctuation above is mine: the notebook has only word dots and a few dashes.</div>
</div>
</div>
</section>

<section id="key">
<h2>The key</h2>
<div class="twocol">
<figure class="photo"><a href="images/page.jpg"><img src="images/page.jpg" alt="The notebook page: three horizontal lines of symbols, a 'Chap X.' line, and two blocks of symbols written sideways"></a>
<figcaption>The page as posted (click to enlarge). The poem is written sideways, at right angles to the quotation; the rest of this report shows it turned 90° anticlockwise so it reads left to right.</figcaption></figure>
<div>
<p>Each letter has one symbol, and every symbol stands for one letter. Words are separated by a dot (sometimes a comma) after nearly every word. One key reads the quotation, the heading and both stanzas, with nothing left over.</p>
<p>Some symbols have a visible logic:</p>
<ul class="notes">
<li><b>I, N, M</b> are 1, 2 and 3 upright strokes, the number of downstrokes (“minims”) each letter takes in handwriting. Written together, I + N looks just like M, and the writer keeps them apart only by spacing (MISSING, PROMISE, ABIDING).</li>
<li><b>D = Δ, L = λ, P = π</b> are the Greek letters with the same sound.</li>
<li>The others (θ for A, # for O, ÷ for R, ⋈ for T, = for F, a dash for E and so on) look arbitrary, or at least have no rule I could find.</li>
</ul>
<p class="muted small">Glyphs in this report are my redrawings of the hand-drawn symbols, not traced from the photo. Counts are over the whole page ({total} letters). X and Z are not used on the page, so their symbols are unknown.</p>
</div>
</div>
<div class="keys" style="margin-top:16px">
<table><tr><th>Letter</th><th>Symbol</th><th class="n">Count</th><th>Looks like</th></tr>
{key_table_a}
</table>
<table><tr><th>Letter</th><th>Symbol</th><th class="n">Count</th><th>Looks like</th></tr>
{key_table_b}
</table>
</div>
</section>

<section id="lines">
<h2>Line by line</h2>
<p class="muted">Each line shows the photo crop, then the same line redrawn from my transcription, then the letters. A dot in the redrawing is the writer's word dot.</p>
<h3>The quotation (top of the page)</h3>
{line_rows(QUOTE, lambda i: f"line {i + 1}")}
<h3>The citation line</h3>
{line_rows([HEADING], lambda i: "Chap X.")}
<h3>The poem, first block (the right-hand columns of the photo)</h3>
{line_rows(POEM1, lambda i: "title" if i == 0 else f"line {i}")}
<h3>The poem, second block (the left-hand columns of the photo)</h3>
{line_rows(POEM2, lambda i: "title" if i == 0 else f"line {i}")}
</section>

<section id="crack">
<h2>How it was broken</h2>
<ol>
<li><b>Word dots give the word lengths.</b> The top three lines split into 17 words. One three-symbol word, <code>θ || Δ</code>, comes up three times, so it is likely AND. That gives A = θ, N = ||, D = Δ.</li>
<li><b>The stroke symbols</b> <code>|</code>, <code>||</code>, <code>|||</code> look like the minims of handwritten i, n and m. With A and N known, <code>||| θ ||</code> becomes MAN and the word after AND becomes WOMAN, which adds W = ✱ and O = #.</li>
<li><b>Word shapes do the rest.</b> The 8-letter word with the pattern <code>T O G E T H E R</code> (same symbol in positions 1 and 5, and in 4 and 7), followed by “in frequent and intimate association”, settles the remaining common letters.</li>
<li><b>The sideways blocks</b> decode with the same key. The only new letters are K, V, Y and J, and each is forced by a single word (KISSES, GIVEN, LIGHTLY, JUST); B had already come from RUBIES in the citation line.</li>
<li><b>Exact-phrase searches</b> of the Internet Archive's full-text index then found both sources (see below). Every word on the page matches them, apart from the small differences listed next.</li>
</ol>
</section>

<section id="compare">
<h2>Comparison with the printed sources</h2>
<table class="cmp">
<tr><th>Printed</th><th>Notebook</th></tr>
<tr><td>Let <del>a</del> man and woman come together in frequent and intimate association, and strong feelings spring up unawar<del>es</del>. <span class="muted small">(Doudney 1887)</span></td>
<td>The notebook leaves out “a”. UNAWAR stops at the right edge of the page and “-es” never appears; the next line starts with the citation, not a continuation.</td></tr>
<tr><td><del>Oh</del>, when for love the kiss is given, this: <span class="muted small">(Stevenson 1934; New Castle News 1934)</span></td>
<td><ins>Ah</ins>, when for love… The notebook has AH both here and in the last line (“ah more”). The writer may have been copying from a different printing.</td></tr>
<tr><td>Unspoken promise of a soul's allegiance—this, / All this, and more, ah more! is in a kiss.</td>
<td>Same words, no punctuation apart from word dots. The apostrophes in WHAT'S and SOUL'S are left out.</td></tr>
<tr><td>…but soon forgotten—this, / Just this and nothing more is in a kiss.</td>
<td>Same words. “— THIS —” is squeezed in at the end of the next column, as a turnover.</td></tr>
</table>
<p class="small muted">The <i>New Castle News</i> of 8 November 1934 printed both stanzas unsigned, under the heading “A Kiss—and—a Kiss (From My Old Scrap-Book)”, so the poem was already going round as a clipping. Stevenson's anthology quotes only the second stanza and credits it to Marion Phelps. I did not find its first printing, so the poem gives no firm date for the page. The Doudney quotation only shows the page was written after 1887.</p>
</section>

<section id="loose">
<h2>Loose ends</h2>
<ul class="notes">
<li><b>Erased false start.</b> Below the citation, on the left, are two very faint, rubbed-out lines in the same symbols, written the normal way across the page. The second line seems to begin with the symbols for IN. KISSES. LI…, the first line of the poem. If so, the writer began the poem across the page, erased it, and copied it sideways instead. The photo is too faint to read the erased lines letter by letter, so this is likely but not verified.
<figure class="photo" style="margin-top:8px;max-width:760px"><img src="images/erased-enhanced.jpg" alt="Contrast-enhanced crop of two faint erased lines of symbols">
<figcaption>Contrast-enhanced crop of the erased lines; the dark column on the right is the start of the sideways poem.</figcaption></figure></li>
<li><b>Unknown letters.</b> X and Z do not occur, and J and Q occur once each. A longer sample of this writer's alphabet would be needed to fill in X and Z.</li>
<li><b>The photos around the notebook</b> (a 1918 Salvation Army Christmas card and a photo of a soldier on an “Armory, Concord, N.H.” card) belong to the poster's collection. Nothing on the page refers to them.</li>
</ul>
</section>

<section id="encoder">
<h2>Write in the notebook's alphabet</h2>
<input id="enc-in" value="What's in a kiss" aria-label="Text to encipher">
<div id="enc-out"></div>
<p class="muted small">X and Z show as dashed boxes because the page never uses them.</p>
</section>

<section id="sources">
<h2>Sources</h2>
<ul class="notes">
<li>Reddit post and photo: <a href="{REDDIT}">r/ciphers 1y8uzaf</a>, by <a href="{OP}">u/peacoatlapdance69</a>.</li>
<li>Sarah Doudney, “The Missing Rubies”, Chapter X “Love's Young Dream”, <i>The Argosy</i> vol. 43 (June 1887), p. 488: <a href="https://archive.org/details/sim_argosy-1866_1887-06_43">archive.org/details/sim_argosy-1866_1887-06_43</a>.</li>
<li>Burton Stevenson, <i>The Home Book of Quotations, Classical and Modern</i>, “Kiss and Kissing” no. 23, credited to Marion Phelps, “What's in a Kiss?” (second stanza): <a href="https://archive.org/details/homebookofquatat000294mbp">archive.org/details/homebookofquatat000294mbp</a>.</li>
<li><i>New Castle News</i> (Pennsylvania), 8 November 1934, “A Kiss—and—a Kiss (From My Old Scrap-Book)”, both stanzas, unsigned: <a href="https://archive.org/details/new-castle-news-1934-11-08">archive.org/details/new-castle-news-1934-11-08</a>.</li>
</ul>
</section>
</main>
<footer>Report built by build_report.py from the transcription in that script; photo crops cut by make_crops.py.</footer>
<script>
const W = {glyph_widths};
const inp = document.getElementById('enc-in'), out = document.getElementById('enc-out');
function draw() {{
  const words = inp.value.toUpperCase().split(/\\s+/).filter(Boolean);
  out.innerHTML = '';
  for (const w of words) {{
    const span = document.createElement('span'); span.className = 'w';
    for (const ch of w) {{
      if (W[ch]) {{
        const h = 38, wd = W[ch] * h / 44;
        span.insertAdjacentHTML('beforeend', `<svg class="g" width="${{wd}}" height="${{h}}" viewBox="0 0 ${{W[ch]}} 44"><use href="#g-${{ch}}"/></svg>`);
      }} else if (ch === 'X' || ch === 'Z') {{
        span.insertAdjacentHTML('beforeend', `<span class="x">${{ch}}?</span>`);
      }}
    }}
    span.insertAdjacentHTML('beforeend', '<span class="dot" style="font:700 22px Georgia,serif">.</span>');
    out.appendChild(span);
  }}
}}
inp.addEventListener('input', draw); draw();
</script>
</body>
</html>
'''

with open("index.html", "w") as f:
    f.write(PAGE)
print("letters:", total, "distinct:", len(counts))
print(" ".join(f"{k}{v}" for k, v in sorted(counts.items())))
