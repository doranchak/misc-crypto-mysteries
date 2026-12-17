"""Build index.html for the "Be a good boy and decipher this for me" report.

Usage: python3.11 -I work/build_report.py <report_dir>
Needs results/{segments,glyphs,summary,cluster_check,extra_checks}.json and img/t_*.png.
"""
import sys, json, html, string

root = sys.argv[1]
seg = json.load(open(f"{root}/results/segments.json"))
G = json.load(open(f"{root}/results/glyphs.json"))
S = json.load(open(f"{root}/results/summary.json"))
CC = json.load(open(f"{root}/results/cluster_check.json"))
EX = json.load(open(f"{root}/results/extra_checks.json"))
lines = [l.rstrip("\n") for l in open(f"{root}/work/plaintext_lines.txt", encoding="utf-8") if l.strip()]
IMG = "src/blro6fzvhv7i1.jpeg"
IW, IH = 1290, 1536
glyphs = G["glyphs"]
counts = S["letter_counts"]
total = S["letters_total"]
tiles = S["tiles"]
para_after = set(S["paragraph_break_after_line"])
sent_start_lines = [s["lines"][0] for s in S["sentences"]]
acro_lines = sent_start_lines[1:]                     # every sentence after the title
body_acro_lines = set(sent_start_lines[1:18])         # the 17 body sentences
sign_lines = set(sent_start_lines[18:])               # With love / M (for...) / This isn't for you
esc = html.escape

POST = "https://www.reddit.com/r/Cipher/comments/1ym3n6h/be_a_good_boy_and_decipher_this_for_me/"
def cm(cid):
    return POST + cid + "/"
def user(u):
    return f'<a href="https://www.reddit.com/user/{u}/">u/{u}</a>'

# ---- key-table descriptions (what each glyph looks like) ----
DESC = {
 "A": ("&#8736; + dot", "an angle (set-square) with a small dot/box inside"),
 "B": ("&#26085;", "squared B: a box with a middle bar"),
 "C": ("&#8735;&#8735;", "two nested L-corners, with a dot at the upper right"),
 "D": ("&#9655;", "right-pointing triangle"),
 "E": ("&#8866; (no top)", "E without its top arm: an L with a short middle arm"),
 "F": ("&#29579;", "an I-beam with a crossbar"),
 "G": ("F, slanted", "top bar, slanted spine and a short middle arm"),
 "H": ("&#12610;", "H closed at the bottom (like Hangul &#12610;)"),
 "I": ("&#407;", "vertical stroke with a crossbar and small feet"),
 "J": ("?", "not used in the letter, so its glyph is unknown"),
 "K": ("|&lt;|", "a K with a closing vertical on the right"),
 "L": ("L + ring", "L with a small ring in its corner"),
 "M": ("&#928;", "Greek Pi"),
 "N": ("|\\", "N without its right leg"),
 "O": ("&#9661;", "downward triangle (nabla)"),
 "P": ("K", "drawn like a K (stem and &lt;)"),
 "Q": ("/ + &#215;", "a slash with a small &#215; under it"),
 "R": ("| + two \\", "stem with two short down-slanting strokes (R reduced to stem, arm and leg)"),
 "S": ("&#8847; over _", "angular S missing its lower right stroke: &#8847; on top of a loose bottom bar"),
 "T": ("two \\", "two short parallel down-slanting strokes, one above the other"),
 "U": ("V", "a V"),
 "V": ("&#923;", "V upside down (Greek Lambda)"),
 "W": ("|||", "three vertical bars"),
 "X": ("&#936;", "trident (Greek Psi)"),
 "Y": ("X", "an X"),
 "Z": ("&#926;", "three bars (Greek Xi)"),
}
FAMILY = [
 ("Still look like their letter", "B D E H I L M N S W".split()),
 ("Borrow another letter's shape", "O U V Y X Z P K".split()),
 ("Abstract shapes", "A C F G Q R T".split()),
]

def tile_img(ch, h=48, cls="tile"):
    name = ch if ch.isalpha() else tiles[ch]["file"]
    t = tiles[ch]
    w = round(t["w"] * h / t["h"])
    return f'<img class="{cls}" src="img/t_{name}.png" width="{w}" height="{h}" alt="glyph for {esc(ch)}">'

# ---- answer / plaintext with paragraph breaks ----
def letter_html():
    out = []
    for i, l in enumerate(lines):
        if i == 0:
            out.append(f'<div class="ttl">{esc(l)}</div>')
            continue
        t = esc(l)
        if i in body_acro_lines:
            t = f'<b class="ac">{t[0]}</b>{t[1:]}'
        elif i in sign_lines:
            t = f'<b class="ac2">{t[0]}</b>{t[1:]}'
        cont = "" if i in sent_start_lines else " cont"
        out.append(f'<div class="pl{cont}">{t}</div>')
        if i in para_after:
            out.append('<div class="gap"></div>')
    return "\n".join(out)

# ---- line-by-line transcription (image sprite + plaintext in the same 17.2 px grid) ----
PITCH = 17.2
X0 = 74.4
def lines_html():
    out = []
    for li, (txt, L) in enumerate(zip(lines, seg["lines"])):
        y0 = L["y0"] - 5
        hgt = L["y1"] - L["y0"] + 10
        right = max(b[2] for b in L["boxes"]) + 6
        if li == 23:
            right = max(right, 846)       # keep the moon emoji in view
        w = right - 64
        cells = []
        for k, c in enumerate(txt):
            cls = "c"
            if k == 0 and li in body_acro_lines:
                cls += " ac"
            elif k == 0 and li in sign_lines:
                cls += " ac2"
            ch = "&nbsp;" if c == " " else esc(c)
            cells.append(f'<span class="{cls}">{ch}</span>')
        tag = "title" if li == 0 else ("&#8618;" if li not in sent_start_lines else "")
        out.append(
            f'<div class="tl"><span class="ln">{li}<small>{tag}</small></span><div class="tlr">'
            f'<div class="spr" style="width:{w}px;height:{hgt}px;background-position:-64px -{y0}px"></div>'
            f'<div class="ptx" style="width:{w}px;padding-left:{X0 - 64:.1f}px">{"".join(cells)}</div></div></div>')
        if li in para_after:
            out.append('<div class="tgap"></div>')
    return "\n".join(out)

# ---- key table ----
def key_rows():
    rows = []
    for ch in string.ascii_uppercase:
        sym, d = DESC[ch]
        n = counts.get(ch, 0)
        img = tile_img(ch) if ch in tiles else '<span class="nog">?</span>'
        pct = f"{100 * n / total:.1f}%" if n else "&ndash;"
        rows.append(f'<tr data-ch="{ch}"><td class="L">{ch}</td><td class="gimg">{img}</td>'
                    f'<td class="gn">{sym}</td><td>{d}</td><td class="n">{n}</td><td class="n">{pct}</td></tr>')
    return "\n".join(rows)

def family_html():
    out = []
    for title, chs in FAMILY:
        cells = "".join(f'<figure class="fg" data-ch="{c}">{tile_img(c, 54)}<figcaption>= <b>{c}</b></figcaption></figure>' for c in chs)
        out.append(f'<div class="fam"><h3>{title}</h3><div class="fgs">{cells}</div></div>')
    return "\n".join(out)

freq_sorted = sorted(counts.items(), key=lambda kv: -kv[1])
freq_html = " ".join(f'<span class="fq"><b>{c}</b>{n}</span>' for c, n in freq_sorted)

# ---- visualizer data ----
vz = []
for g in glyphs:
    if g["ch"] == "\U0001F319":
        continue
    L = seg["lines"][g["line"]]
    x0, x1 = g["cell"][0], g["cell"][2]
    y0, y1 = L["y0"] - 3, L["y1"] + 3
    acro = 1 if (g["col"] == 0 and g["line"] in body_acro_lines) else (2 if (g["col"] == 0 and g["line"] in sign_lines) else 0)
    vz.append([g["ch"], round(100 * x0 / IW, 3), round(100 * y0 / IH, 3), round(100 * (x1 - x0) / IW, 3),
               round(100 * (y1 - y0) / IH, 3), g["line"], acro])
TILES_JS = {ch: {"src": f"img/t_{ch if ch.isalpha() else tiles[ch]['file']}.png", "w": t["w"], "h": t["h"]}
            for ch, t in tiles.items()}

nn_bad = CC["nn_bad"]
variants = EX["variants"]
worst_var = min(v["min_sim_to_mean"] for v in variants.values())
EXT = EX["extractions"]

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>"Be a good boy and decipher this for me": rune-style font letter with an acrostic</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#2f6b55;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --gold:#b8892e;--gold-soft:#f7ecd3;--hl:#ffe08a;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#7cc4a6;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;
  --gold:#e3b660;--gold-soft:#3a3020;--hl:#7a6420}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1160px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:26px;margin:0 0 4px;letter-spacing:-.01em;line-height:1.25}}
.sub{{color:var(--muted);font-size:14px}}
h2{{font-size:21px;margin:0 0 8px;padding-top:12px;border-top:1px solid var(--line)}}
h3{{font-size:15px;margin:16px 0 6px}}
section{{margin-top:38px}}
a{{color:var(--blue)}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 20px;margin:12px 0}}
.hidden-msg{{background:var(--gold-soft);border:1px solid var(--gold);border-radius:10px;padding:16px 20px}}
.hidden-msg .big{{font:700 28px/1.3 var(--mono);letter-spacing:.08em}}
.hidden-msg .big .s{{color:var(--muted);font-weight:400;font-size:20px}}
.letter{{font:15.5px/1.6 Georgia,"Times New Roman",serif}}
.letter .ttl{{font-weight:700;letter-spacing:.06em;margin-bottom:10px}}
.letter .pl.cont{{margin-left:0}}
.letter .gap{{height:12px}}
b.ac{{color:var(--bg);background:var(--gold);border-radius:3px;padding:0 3px}}
b.ac2{{color:var(--gold);border:1px dashed var(--gold);border-radius:3px;padding:0 2px}}
nav.toc ol{{columns:2;column-gap:40px;margin:6px 0 0 20px;padding:0}}
nav.toc li{{margin:3px 0}}
table{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}}
th,td{{padding:5px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
tr:last-child td{{border-bottom:0}}
td.L{{font:700 20px var(--mono);color:var(--accent);width:44px;text-align:center}}
td.gimg{{width:70px;background:#fff}} td.gimg img{{display:block}}
td.gn{{font-size:17px;width:120px;white-space:nowrap}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums;width:64px}}
.nog{{display:inline-block;width:38px;height:48px;border:1px dashed var(--muted);border-radius:4px;text-align:center;line-height:46px;color:var(--muted)}}
tr.hl td{{background:var(--hl)}}
.fams{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}}
.fam{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:6px 14px 12px}}
.fgs{{display:flex;flex-wrap:wrap;gap:8px}}
figure.fg{{margin:0;text-align:center;background:#fff;border:1px solid var(--line);border-radius:6px;padding:4px 6px;color:#1f2328}}
figure.fg img{{display:block;margin:0 auto}}
figure.fg figcaption{{font-size:13px}}
.fq{{display:inline-block;margin:2px 4px 2px 0;padding:1px 6px;border:1px solid var(--line);border-radius:4px;font:13px var(--mono);background:var(--panel)}}
.fq b{{color:var(--accent);margin-right:4px}}
ul.notes li,ol.steps li{{margin:6px 0}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}}
/* visualizer */
.vctl{{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;margin:8px 0}}
.vctl label{{cursor:pointer;user-select:none}}
#vinfo{{font:14px var(--mono);min-height:22px;color:var(--accent)}}
.viz{{position:relative;max-width:1000px;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}}
.viz img{{display:block;width:100%;height:auto}}
.gb{{position:absolute;border-radius:2px;cursor:crosshair}}
.gb:hover{{outline:1.5px solid #2a6f97}}
.viz .gb.same{{background:rgba(255,200,40,.45)}}
.viz.acro .gb.a1{{background:rgba(184,137,46,.55);outline:2px solid #b8892e}}
.viz.acro .gb.a2{{outline:2px dashed #b8892e}}
.viz.over .gb::after{{content:attr(data-p);position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
  background:rgba(255,255,255,.86);color:#1b5e45;font:700 var(--fs,12px)/1 var(--mono)}}
/* transcription */
.tlist{{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 6px;color:#1f2328}}
.tl{{display:flex;align-items:flex-start;gap:6px;margin:2px 0}}
.tl .ln{{width:34px;flex:none;text-align:right;color:#8a8f98;font:11px var(--mono);padding-top:6px}}
.tl .ln small{{display:block;font-size:10px}}
.spr{{background-image:url({IMG});background-repeat:no-repeat}}
.ptx{{font:600 13px var(--mono);white-space:nowrap;line-height:18px;color:#1b5e45}}
.ptx .c{{display:inline-block;width:{PITCH}px;text-align:left;padding-left:2px}}
.ptx .c.ac{{background:#b8892e;color:#fff;border-radius:2px}}
.ptx .c.ac2{{outline:1px dashed #b8892e;color:#8a6420}}
.tgap{{height:12px;border-bottom:1px dotted #ddd;margin-bottom:8px}}
/* encoder / decoder */
textarea,#enc-in{{width:100%;font:15px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}}
.gout{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px;margin-top:8px;min-height:70px;display:flex;flex-wrap:wrap;align-items:flex-end;gap:2px 0}}
.gout img{{height:40px;width:auto}}
.gout .sp{{width:20px}} .gout .br{{flex-basis:100%;height:4px}}
.gout .x{{height:40px;min-width:22px;display:inline-flex;align-items:center;justify-content:center;color:#8a6420;border:1px dashed #b8892e;border-radius:3px;font:600 14px var(--mono);padding:0 3px}}
.kbd{{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}}
.kbd button{{background:#fff;border:1px solid var(--line);border-radius:5px;padding:2px 3px;cursor:pointer}}
.kbd button img{{display:block;height:36px;width:auto}}
.kbd button.t{{font:13px var(--mono);color:#1f2328;padding:2px 10px}}
.dec-out{{font:600 17px var(--mono);letter-spacing:.04em;background:var(--good-soft);border:1px solid var(--good);border-radius:6px;padding:8px 12px;margin-top:8px;min-height:40px;white-space:pre-wrap}}
.btn{{font:13px -apple-system,sans-serif;padding:5px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);cursor:pointer}}
#selftest{{font:13px var(--mono)}}
footer{{max-width:1160px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}}
</style>
</head>
<body>
<header>
<h1>&ldquo;Be a good boy and decipher this for me&rdquo;: a letter set in a rune-style font, hiding an acrostic</h1>
<div class="sub">r/Cipher post <a href="{POST}">1ym3n6h</a> by {user("Delicious-Data6267")}, 2026-12-16 07:21 UTC. One screenshot, no text.</div>
<div class="status">Solved: one glyph per letter (a decorative substitution font). The sentence initials spell I MISS YOU BUT NO MORE</div>
</header>
<main>

<section id="answer">
<h2>Verdict</h2>
<div class="hidden-msg">
<div class="muted small">Hidden message: the first letter of each sentence. Each sentence starts on a new line.</div>
<div class="big">I MISS YOU BUT NO MORE <span class="s">+ W M T</span></div>
<p class="small" style="margin:6px 0 0">The 17 sentences of the body spell <b>I MISS YOU BUT NO MORE</b>. The last three lines are the sign-off
(<b>W</b>ith love&hellip; / <b>M</b> (for misssssss u) / <b>T</b>his isn't for you) and add W M T.
{user("delaziu")} posted this answer first, in a <a href="{cm('19u7bc0didfhf')}">spoilered comment</a>: &ldquo;I MISS YOU BUT NO MORE WMT (waste my time?)&rdquo;.
I confirmed it independently from a full transcription of all 905 glyphs.</p>
</div>
<p>The image is an ordinary English letter typed in a decorative, monospaced &ldquo;rune&rdquo; font. Each of the 25 letters used has exactly one glyph. There is no key, shift or transposition.
The heading <code>GOOD BOY</code> (the &ldquo;clue&rdquo; u/delaziu mentions) is the crib that opens it. Decoded, with the acrostic letters marked:</p>
<div class="card letter">
{letter_html()}
<div class="muted small" style="margin-top:8px">(The image ends the &ldquo;With love&rdquo; line with a gold crescent-moon emoji.)</div>
</div>
</section>

<nav class="toc card" aria-label="contents"><b>Contents</b>
<ol>
<li><a href="#answer">Verdict and decoded letter</a></li>
<li><a href="#source">Source and citations</a></li>
<li><a href="#viz">Visualizer: the image with the plaintext overlaid</a></li>
<li><a href="#transcription">Transcription, line by line</a></li>
<li><a href="#method">How it was read and checked</a></li>
<li><a href="#key">Full key table (letter &rarr; glyph, glyph &rarr; letter)</a></li>
<li><a href="#encoder">Encoder / decoder</a></li>
<li><a href="#ruled-out">Ruled out / other checks</a></li>
<li><a href="#open">Open questions</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>

<section id="source">
<h2>Source and citations</h2>
<ul class="notes">
<li><b>Post:</b> <a href="{POST}">&ldquo;Be a good boy and decipher this for me&rdquo;</a>, r/Cipher, by {user("Delicious-Data6267")} (2026-12-16 07:21 UTC). No body text.
Image: <a href="https://i.redd.it/blro6fzvhv7i1.jpeg">i.redd.it/blro6fzvhv7i1.jpeg</a> (1290&times;1536 phone screenshot, saved as <code>{IMG}</code>).</li>
<li><b>Comments</b> (all 4):
<ul>
<li>{user("ILYRMK")}: <a href="{cm('19u777hq7skgy')}">&ldquo;lmao not with that attitude&rdquo;</a> (07:49 UTC).</li>
<li>{user("pisstopher_throbbin")}: <a href="{cm('19u77zw4n4tk5')}">&ldquo;um run that back rq&rdquo;</a> (08:07 UTC).</li>
<li>{user("delaziu")}, replying to u/ILYRMK: <a href="{cm('19u7arkyusvqd')}">&ldquo;Good boy is a clue, not attitude.&rdquo;</a> (09:09 UTC).</li>
<li>{user("delaziu")}: <a href="{cm('19u7bc0didfhf')}">&ldquo;The answer is: &gt;!I MISS YOU BUT NO MORE WMT (waste my time?)!&lt;&rdquo;</a> (09:21 UTC). <b>First solution; credit to u/delaziu.</b></li>
</ul></li>
<li><b>Context from the poster's history:</b> u/Delicious-Data6267 writes open letters and poems on r/UnsentLetters, r/justpoetry and similar subreddits.
A day earlier they posted <a href="https://www.reddit.com/r/justpoetry/comments/1yl8h93/m_is_for/">&ldquo;M is for&rdquo;</a> (r/justpoetry, 2026-12-15): &ldquo;Missing you &hellip;&rdquo;.
That matches this letter's sign-off <code>M (FOR MISSSSSSS U)</code>. The poster also commented on the same week's
<a href="https://www.reddit.com/r/Cipher/comments/1ylfpkj/somewhat_hard_cipher/">&ldquo;Somewhat hard cipher&rdquo;</a> thread (see <a href="../somewhat-hard-cipher-three-alphabets/">that report</a>).</li>
<li><b>Data access:</b> post and comments were fetched from the Arctic Shift Reddit archive
(<code>arctic-shift.photon-reddit.com/api/posts/ids?ids=1ym3n6h</code>, <code>/api/comments/search?link_id=1ym3n6h</code>, and author searches for the poster). The raw JSON is in <code>src/</code>.</li>
<li><b>Not part of this week's challenge series.</b> The r/codes / r/Cipher chain by u/Observer_E381, u/verso0591 and u/SIGNAL_7919
(<a href="../observer-e381-seek-first-gate/">Observer E381</a>, <a href="../verso-0591-subject-intake/">VERSO 0591</a>, <a href="../(unresolved)/7919-bound-inside-the-circle/">7919</a>) has a different author.
This post has no stage numbering, URL, key or next step. It is a personal letter. u/delaziu also posts in that chain, but only as a solver.</li>
</ul>
</section>

<section id="viz">
<h2>Visualizer</h2>
<p class="muted small">The original screenshot. Hover over any glyph to see its letter and light up every glyph of the same letter.
The boxes come from the fixed character grid (see <a href="#method">method</a>), not from hand placement.</p>
<div class="vctl">
<label><input type="checkbox" id="v-over"> show plaintext over the glyphs</label>
<label><input type="checkbox" id="v-acro" checked> mark the acrostic (sentence initials)</label>
<span id="vinfo">&nbsp;</span>
</div>
<div class="viz acro" id="vizbox"><img src="{IMG}" width="{IW}" height="{IH}" alt="the posted screenshot: about 26 lines of text in an angular rune-like font, headed by two short words"></div>
</section>

<section id="transcription">
<h2>Transcription, line by line</h2>
<p class="muted small">Each strip is cut straight from the image. Below it is the reading, placed on the same 17.2&nbsp;px character grid, so every letter sits under its glyph.
&#8618; = continuation of the sentence on the line above. Filled gold = body acrostic letter; dashed = sign-off line.</p>
<div class="tlist">
{lines_html()}
</div>
<p class="small muted">Plain-text copy: <a href="results/plaintext.txt">results/plaintext.txt</a>. Per-glyph boxes and letters: <a href="results/glyphs.json">results/glyphs.json</a>.</p>
</section>

<section id="method">
<h2>How it was read and checked</h2>
<ol class="steps">
<li><b>Crib from the title.</b> The post says &ldquo;be a good boy&rdquo; and the image is headed by a 4-letter word with a double letter, then a 3-letter word: <code>GOOD BOY</code>.
That gives G, O, D, B, Y (&#9661; = O, &#9655; = D, &#26085; = B, X = Y). The same two words come back in line 21: &ldquo;Even the cleverest GOOD BOY should understand that&rdquo;.</li>
<li><b>Common words.</b> The first line starts with a one-letter word, then a 4-letter word with a double letter, then a 3-letter word that recurs everywhere:
<code>I MISS THE</code>. With &#407; = I, &#928; = M, the angular S, and THE (two strokes = T, &#12610; = H, E-without-top = E), the rest reads as plain English.
Most glyphs still look roughly like their letters (B, D, E, H, I, L, M, N, S, W). A few borrow another letter's shape (V = U, &Lambda; = V, X = Y, &Psi; = X, &Xi; = Z, a K-shape = P).</li>
<li><b>The font is monospaced.</b> Every character, space and punctuation mark takes one 17.2&nbsp;px cell. Per-line fits give a pitch of {min(f[1] for f in G['line_fits']):.3f}&ndash;{max(f[1] for f in G['line_fits']):.3f}&nbsp;px, all starting at x&nbsp;&asymp;&nbsp;{min(f[0] for f in G['line_fits']):.1f}&ndash;{max(f[0] for f in G['line_fits']):.1f}.
I laid the reading on that grid: in all 26 lines, <b>every cell with ink has a character in the reading and every space is blank</b> (0 mismatches over {sum(len(l) for l in lines)} cells).
So no glyph was skipped or invented, and the spacing carries nothing extra.</li>
<li><b>Each glyph class is one letter.</b> I compared every glyph image with every other one (pixel cosine similarity with &plusmn;1&nbsp;px shift), without using the reading.
For {905 - len(nn_bad)} of the 905 letter glyphs, the most similar other glyph has the same letter. The two exceptions are the only X (&Psi;) and the only Z (&Xi;), which have no twin to match.
Every glyph is also close to its own letter's average shape (lowest similarity {worst_var:.2f}). So there are no alternative glyph forms that could hide a second channel.</li>
<li><b>Frequencies</b> look like normal English: {freq_html} (J does not occur).</li>
<li><b>Acrostic.</b> Each sentence starts on a new line. Their initials read
<code>{EXT['first_letters_of_sentence_lines']}</code> = <b>I MISS YOU BUT NO MORE</b> + W M T.
This is the message u/delaziu posted. The final letter of the body is the E of &ldquo;<b>E</b>ven the cleverest good boy should understand that&rdquo;, so the body acrostic ends on MORE.
The sign-off lines (&ldquo;With love&hellip;&rdquo;, &ldquo;M (for misssssss u)&rdquo;, &ldquo;This isn't for you.&rdquo;) give WMT.</li>
</ol>
</section>

<section id="key">
<h2>Full key table</h2>
<p class="muted small">Letter &rarr; glyph. Each sample is cut from the screenshot (enlarged 3&times;). The substitution is one-to-one, so this is also glyph &rarr; letter. &ldquo;Count&rdquo; is the number of uses in the letter ({total} letters).</p>
<table id="keytab">
<thead><tr><th>Letter</th><th>Glyph</th><th>Looks like</th><th>Description</th><th class="n">Count</th><th class="n">Share</th></tr></thead>
<tbody>
{key_rows()}
</tbody></table>
<h3>Glyph &rarr; letter, grouped by shape</h3>
<div class="fams">
{family_html()}
</div>
<p class="small muted">Punctuation is ordinary: {tile_img('.', 30)} period, {tile_img(',', 30)} comma, {tile_img("'", 30)} apostrophe, {tile_img('(', 30)}{tile_img(')', 30)} parentheses, {tile_img(chr(0x2014), 30)} em dash. There are no digits in the letter.</p>
</section>

<section id="encoder">
<h2>Encoder / decoder</h2>
<h3>Encode</h3>
<p class="muted small">Type text to render it with glyphs cut from the screenshot. J (never used in the letter) and unknown characters show as dashed boxes.</p>
<input id="enc-in" value="Good boy" maxlength="400" aria-label="text to encode">
<div class="gout" id="enc-out" aria-live="polite"></div>
<p><button class="btn" id="to-dec">send this glyph string to the decoder &darr;</button></p>
<h3>Decode</h3>
<p class="muted small">Click glyphs to build a ciphertext (or send one from the encoder). The plaintext appears below.</p>
<div class="kbd" id="kbd"></div>
<div class="gout" id="dec-glyphs"></div>
<div class="dec-out" id="dec-out"></div>
<p id="selftest" class="muted"></p>
</section>

<section id="ruled-out">
<h2>Ruled out / other checks</h2>
<ul class="notes">
<li><b>No second cipher layer.</b> The decoded text is fluent English throughout, and the glyph-to-letter map is fixed (no polyalphabetic drift: the same glyph gives the same letter on line 1 and line 25).</li>
<li><b>Other extractions give nothing:</b> last letters of sentences <code>{EXT['last_letters_of_sentences']}</code>; first letters of paragraphs <code>{EXT['first_letters_of_paragraphs']}</code>;
second letters of the body sentences <code>{EXT['second_letters_of_sentences']}</code>; first letters of all words (196 letters, in <code>results/extra_checks.json</code>) do not read as text.</li>
<li><b>No glyph variants or spacing tricks.</b> 0 grid mismatches. Every glyph matches its letter's average shape, with no oddly drawn copies that could mark bits.</li>
<li><b>The moon emoji</b> after &ldquo;build both.&rdquo; is a normal gold crescent-moon emoji in the phone's emoji font, not a cipher symbol. The letter itself mentions moonlight (sentence 2).</li>
<li><b>Font look-alikes considered:</b> Elder Futhark / Anglo-Saxon runes, Tifinagh, Old Italic and Greek all share a few shapes (&Pi;, &Psi;, &Xi;, &Lambda;, &#9661;), but none matches the whole set or the letter assignments.
The glyphs were built to suggest the Latin letters, so it reads as a decorative &ldquo;rune-style&rdquo; display font rather than a historical script.</li>
</ul>
</section>

<section id="open">
<h2>Open questions</h2>
<ul class="notes">
<li><b>Is WMT meant?</b> u/delaziu read the whole run as &ldquo;&hellip; NO MORE WMT (waste my time?)&rdquo;. The body acrostic ends cleanly on MORE, and the W, M and T come from the sign-off formula.
The &ldquo;M (for &hellip;)&rdquo; line echoes the poster's own &ldquo;M is for / Missing you&rdquo; post, so it reads as a signature rather than part of a hidden word. The poster has not confirmed either way.</li>
<li><b>Which font?</b> I could not identify the monospaced decorative font. It may come from a phone &ldquo;fancy font&rdquo;/keyboard app or an online cipher-font generator. Its glyph for J is unknown.</li>
</ul>
</section>

<section id="files">
<h2>Files</h2>
<ul class="notes small">
<li><code>src/blro6fzvhv7i1.jpeg</code>: the posted image. <code>src/*.json</code>: archived post, comments and the poster's post/comment lists (Arctic Shift).</li>
<li><code>work/segment.py</code>: finds text lines and ink runs. <code>work/align.py</code>: per-line grid fit, glyph cutting, the grid check and the reading-free similarity checks.
<code>work/make_assets.py</code>: glyph tiles, plaintext and acrostic. <code>work/extra_checks.py</code>: variant and extraction checks. <code>work/build_report.py</code>: this page.</li>
<li><code>work/plaintext_lines.txt</code>: the reading, one image line per text line. <code>results/</code>: <code>plaintext.txt</code>, <code>glyphs.json</code>, <code>segments.json</code>, <code>summary.json</code>, <code>cluster_check.json</code>, <code>extra_checks.json</code>.</li>
</ul>
</section>

</main>
<footer>
Puzzle: u/Delicious-Data6267 on <a href="{POST}">r/Cipher</a>. First solution: u/delaziu. Page generated by <code>work/build_report.py</code>.
</footer>
<script>
const VZ = {json.dumps(vz, separators=(",", ":"))};
const T = {json.dumps(TILES_JS, separators=(",", ":"), ensure_ascii=False)};
const COUNTS = {json.dumps(counts)};
const PLAIN = {json.dumps(chr(10).join(lines[:23] + [lines[23].replace(chr(0x1F319), '').rstrip()] + lines[24:]), ensure_ascii=False)};

// ---------- visualizer ----------
const viz = document.getElementById('vizbox'), vinfo = document.getElementById('vinfo');
const boxes = [];
VZ.forEach((g, i) => {{
  const [ch, x, y, w, h, line, ac] = g;
  const s = document.createElement('span');
  s.className = 'gb' + (ac === 1 ? ' a1' : ac === 2 ? ' a2' : '');
  s.style.left = x + '%'; s.style.top = y + '%'; s.style.width = w + '%'; s.style.height = h + '%';
  s.dataset.ch = ch; s.dataset.p = ch === '\\u2014' ? '\\u2014' : ch;
  s.title = ch;
  viz.appendChild(s); boxes.push(s);
}});
function same(ch, on) {{ boxes.forEach(b => b.classList.toggle('same', on && b.dataset.ch === ch)); }}
viz.addEventListener('mouseover', e => {{
  const b = e.target.closest('.gb'); if (!b) return;
  const ch = b.dataset.ch; same(ch, true);
  vinfo.textContent = /[A-Z]/.test(ch) ? `glyph = ${{ch}}  (${{COUNTS[ch]}} of {total} letters)` : `punctuation: ${{ch}}`;
  document.querySelectorAll('#keytab tr').forEach(r => r.classList.toggle('hl', r.dataset.ch === ch));
}});
viz.addEventListener('mouseleave', () => {{ same('', false); vinfo.innerHTML = '&nbsp;'; document.querySelectorAll('#keytab tr.hl').forEach(r => r.classList.remove('hl')); }});
function fs() {{ viz.style.setProperty('--fs', (viz.clientWidth / {IW} * 15).toFixed(1) + 'px'); }}
window.addEventListener('resize', fs); fs();
document.getElementById('v-over').addEventListener('change', e => viz.classList.toggle('over', e.target.checked));
document.getElementById('v-acro').addEventListener('change', e => viz.classList.toggle('acro', e.target.checked));

// ---------- encoder ----------
function glyphEl(ch) {{
  if (ch === ' ') {{ const s = document.createElement('span'); s.className = 'sp'; return s; }}
  if (ch === '\\n') {{ const s = document.createElement('span'); s.className = 'br'; return s; }}
  const t = T[ch];
  if (t) {{ const im = document.createElement('img'); im.src = t.src; im.alt = ch; im.title = ch; im.dataset.ch = ch; return im; }}
  const s = document.createElement('span'); s.className = 'x'; s.textContent = ch; s.title = 'no glyph known'; s.dataset.ch = ch; return s;
}}
function encode(text) {{ return Array.from(text.toUpperCase().replace(/[\\u2018\\u2019]/g, "'")); }}
const encIn = document.getElementById('enc-in'), encOut = document.getElementById('enc-out');
function renderEnc() {{ encOut.textContent = ''; encode(encIn.value).forEach(c => encOut.appendChild(glyphEl(c))); }}
encIn.addEventListener('input', renderEnc); renderEnc();

// ---------- decoder ----------
// the ciphertext is a list of glyph ids; a glyph id is the tile it shows (which is how the letter's glyph is identified)
let dec = [];
const decG = document.getElementById('dec-glyphs'), decOut = document.getElementById('dec-out');
const GLYPH_TO_LETTER = {{}}; Object.keys(T).forEach(k => GLYPH_TO_LETTER[T[k].src] = k);
function decode(ids) {{ return ids.map(id => id === ' ' ? ' ' : id === '\\n' ? '\\n' : (GLYPH_TO_LETTER[id] ?? '?')).join(''); }}
function renderDec() {{
  decG.textContent = '';
  dec.forEach(id => {{ const ch = GLYPH_TO_LETTER[id]; decG.appendChild(glyphEl(id === ' ' ? ' ' : id === '\\n' ? '\\n' : (ch ?? '?'))); }});
  decOut.textContent = decode(dec);
}}
const kbd = document.getElementById('kbd');
Object.keys(T).forEach(k => {{
  const b = document.createElement('button'); const im = document.createElement('img');
  im.src = T[k].src; im.alt = 'glyph'; b.appendChild(im); b.title = 'glyph'; b.onclick = () => {{ dec.push(T[k].src); renderDec(); }};
  kbd.appendChild(b);
}});
[['space', () => dec.push(' ')], ['new line', () => dec.push('\\n')], ['\\u232b', () => dec.pop()], ['clear', () => {{ dec = []; }}]].forEach(([lab, f]) => {{
  const b = document.createElement('button'); b.className = 't'; b.textContent = lab; b.onclick = () => {{ f(); renderDec(); }}; kbd.appendChild(b);
}});
function toIds(chars) {{ return chars.map(c => c === ' ' || c === '\\n' ? c : (T[c] ? T[c].src : 'unknown:' + c)); }}
document.getElementById('to-dec').onclick = () => {{ dec = toIds(encode(encIn.value)); renderDec(); }};
renderDec();

// ---------- self-test: encode the whole letter, decode it again ----------
(function () {{
  const chars = encode(PLAIN);
  const back = decode(toIds(chars));
  const ok = back === PLAIN.toUpperCase();
  const n = chars.filter(c => /[A-Z]/.test(c)).length;
  document.getElementById('selftest').textContent =
    `Round-trip self-test (encode the whole decoded letter, then decode the glyph string): ${{ok ? 'passed' : 'FAILED'}} for ${{chars.length}} characters (${{n}} letters).`;
  document.body.dataset.selftest = ok ? 'pass' : 'fail';
}})();
</script>
</body>
</html>
"""
open(f"{root}/index.html", "w", encoding="utf-8").write(page)
print("wrote index.html", len(page), "bytes;", len(vz), "visualizer boxes")
