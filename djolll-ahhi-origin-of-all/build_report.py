#!/usr/bin/env python3
"""Build index.html for the r/codes dvoiw9 "Origin of all" page (u/djolll's Anterkushian script).

Inputs: transcription.txt (column-major token transcription, one line per column).
The page data (columns, glosses, sentences, photo geometry, key table) is embedded as JSON;
glyph drawings, the photo viewer, the reconstruction and the encoder/decoder are client-side JS.
Run:  python3 build_report.py
"""
import html
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ transcription
COLS = []
for line in open(os.path.join(HERE, 'transcription.txt'), encoding='utf-8'):
    m = re.match(r'^C(\d\d):\s*(.*)$', line.strip())
    if m:
        COLS.append(m.group(2).split())
assert len(COLS) == 27, len(COLS)

GLOSS = [
    'In the primordial darkness of the void,',
    'only one soul wandered aimlessly for',
    'countless ages. The One was alone, and he',
    'thought. He thought for 300 years of the world he',
    "would create; the One's mighty vision was, at",
    'last, completed. The only thing left for',
    'him to do was to bring his vision to',
    'life. However, not even the mighty One himself',
    'could create something from nothing. To',
    'create the world, he needed to give up his',
    'body and soul. Then(?), in his selfless',
    'determination to create, [he] made the first and',
    'greatest of the holy sacrifices, and tore',
    'himself apart. From his skin came the',
    'soil; his bones form the mountains and',
    'valleys. From his eyes came the blue day and',
    'black night skies. From his blood came the',
    'seas; his saliva formed the inland lakes',
    'and rivers. From his hairs came the',
    'ever-growing forests and grasslands. From',
    'his own flesh, his still-living soul',
    'moulded the bodies of all animals and',
    'men. His soul was spread unevenly to',
    'all the lifeless skeletons, giving the gift',
    'of life. The largest part of his soul, he',
    'gave to [beasts?], [?], [?], granting them',
    'strength(s) and [at the …?] … worship(?) …',
]

# The writer's own spelling (normalised from the glyphs: e/i, o/u, l/w chosen by context as he
# did in his comment), sentence by sentence, with the English. [?] = not read with confidence.
SENTENCES = [
    (1, 3, 'In þ praymortial darknes of þ voyd, ounly wan soul wandrd eymlesly for kauntles ages.',
     'In the primordial darkness of the void, only one soul wandered aimlessly for countless ages.'),
    (3, 4, 'Þe wan waz aloun end he þot.', 'The One was alone, and he thought.'),
    (4, 6, "He þot for 300 jrs ef þ wrld he wud kreyt, þe wan's mayty vižn waz, et last, kompleked.",
     "He thought for 300 years of the world he would create; the One's mighty vision was, at last, completed."),
    (6, 8, 'Þ ounly þeng left for hem to du waz to breng, hez vežn to layf.',
     'The only thing left for him to do was to bring his vision to life.'),
    (8, 9, 'Howevr not evn mayty þe wan hemself kud kreeyt somteng from noteng.',
     'However, not even the mighty One himself could create something from nothing.'),
    (9, 11, 'To krieyt þ wrld, he neded tu gev ap hez bode end sowl.',
     'To create the world, he needed to give up his body and soul.'),
    (11, 14, 'Þenan, en hez selfles detrmeneyšn to krieyt, mejd þ frst end greytest of þ howly sekrefayses, end tor hemself apart.',
     'Then, in his selfless determination to create, [he] made the first and greatest of the holy sacrifices, and tore himself apart.'),
    (14, 16, 'From hez sken bkeym þ soyl, hez bonz form þ mowntens end valeys.',
     'From his skin came the soil; his bones form the mountains and valleys.'),
    (16, 17, 'From hez ayz bkeym þ blu dey, end blek nayt skayz.',
     'From his eyes came the blue day and the black night skies.'),
    (17, 19, 'From hez blad bkeym þ siz, hez salayva formend þ enlnd leyks end revers.',
     'From his blood came the seas; his saliva formed the inland lakes and rivers.'),
    (19, 20, 'From hez heyrs bkeym þ evr groweng forests end greslends.',
     'From his hairs came the ever-growing forests and grasslands.'),
    (20, 23, 'From hez own fleš, hez stel leveng sowl mowlded þ bodez of ol enemals end men.',
     'From his own flesh, his still-living soul moulded the bodies of all animals and men.'),
    (23, 25, 'Hez sowl waz spred anevenly to ol þ layfles skeltons, geveng þ geft of layf.',
     'His soul was spread unevenly to all the lifeless skeletons, giving [them] the gift of life.'),
    (25, 27, 'Þ lardžest part of hez sowl, h[e] gev tu b[?]ests, o[?]d, o[?]n, grenteng þem strenþs end et þen[?]stsale[?] wršep[?] o[?]l …',
     'The largest part of his soul he gave to [beasts?], [?], [?], granting them strength(s) and … worship(?) … (the page ends here; the excerpt goes on)'),
]

# ------------------------------------------------------------------ photo geometry (yl9oghn4uey31.jpg, 3000x4000)
# Column centre lines measured on the original photo: x at the top row line and at y=3930.
XT = [370, 455, 535, 620, 710, 795, 885, 980, 1075, 1160, 1250, 1335, 1420, 1495, 1585, 1660, 1750, 1830, 1895,
      1975, 2050, 2130, 2210, 2280, 2360, 2420, 2490]
XB12 = [290, 380, 500, 610, 720, 840, 940, 1050, 1150, 1260, 1360, 1460]
MEAS = {25: (2350, 2700), 26: (2425, 2787), 27: (2500, 2887)}   # x at y=870 and y=3515


def centre(c):
    """(x_top, y_top, x_bot, y_bot) of column c's centre line."""
    yt = 715 + 3.5 * (c - 1)
    if c in MEAS:
        a, b = MEAS[c]
        f = lambda y: a + (b - a) * (y - 870) / (3515 - 870)
        return (f(yt), yt, f(3930), 3930)
    xb = XB12[c - 1] if c <= 12 else 1480 + (c - 12) * 101
    return (XT[c - 1], yt, xb, 3930)


GEOM = [centre(c) for c in range(1, 28)]

# ------------------------------------------------------------------ key table
# (code, letter(s) in the key, how the writer drew it, note)
KEY = [
    ('A', 'A', 'vertical stroke with one dot ("i with dot")', ''),
    ('B', 'B', 'cup with a bar on top', ''),
    ('V', 'V', 'M with two dots below', ''),
    ('G', 'G', '∪ on ∩ (hourglass)', ''),
    ('D', 'D', 'hourglass with dots', ''),
    ('DJ', 'Đ', 'tall 8 with dots', 'not in the text'),
    ('E', 'E, I', 'stem with crossbar and a hook (like わ)', 'e and i share one glyph'),
    ('O', 'O, U', 'the E glyph with a small closed loop', 'o and u share one glyph'),
    ('ZH', 'Ž', 'plain cross', 'only in vižn / vežn'),
    ('Z', 'Z', 'X with dots', 'often drawn as a bare X or a slash'),
    ('J', 'J', '∧ with two dots below', 'the y sound (jrs = years)'),
    ('K', 'K', 'arrow ↑ with a crossbar', ''),
    ('L', 'L, W', 'ellipse with a horizontal line', 'l and w share one glyph'),
    ('LJ', 'Lj', 'ellipse with a cross', 'not in the text'),
    ('M', 'M', 'b shape', ''),
    ('N', 'N', 'flat disk, often with segment lines', ''),
    ('NJ', 'Nj', 'disk with a vertical stroke', 'not in the text'),
    ('P', 'P', 'X over ∩', ''),
    ('R', 'R', 'X / hourglass with tick marks', ''),
    ('S', 'S', 'S', ''),
    ('T', 'T', 'loop on a triangle (an & / 8 with feet)', ''),
    ('TJ', 'Ć', 'T with a mark', 'not in the text'),
    ('F', 'F', 'Y over ∩ with a dot', ''),
    ('H', 'H', 'Y over ∩ with a bar', ''),
    ('C', 'C (ts)', 'ℓ', 'not in the text'),
    ('CH', 'Č', 'ℓ with a crossbar', 'not in the text'),
    ('DZH', 'Dž', 'Ψ', 'lardžest = largest'),
    ('SH', 'Š', '$', 'detrmeneyšn, fleš, wršep'),
    ('GR', 'Gr', 'tall hourglass', 'greytest, groweng, greslends'),
    ('TH', 'þ (th, the)', 'þ with a crossbar', 'the commonest glyph: "the" is often þ alone'),
    ('TH2', 'þ (variant)', 'loop on a stem with a crossbar (♀)', 'used in þe wan, þenan'),
    ('AY', 'Ay', '∧ with a stem through it', ''),
    ('OY', 'Oy', 'arrow on a 9', ''),
    ('EY', 'Ey', 'arrow on the E glyph', ''),
    ('IEY', 'Iey', 'arrow on a circle', ''),
    ('LY', 'Ly', 'eye with a dot', ''),
    ('OU', 'Ou, Ow', 'vertical with two dots ("rarely used")', 'in fact common'),
    ('OR', 'Or', 'arrow through a dome on a bar', ''),
    ('ST', 'St', 'dark triangle on a wavy base', ''),
    ('TY', 'Ty', '& joined to ψ', 'mayty'),
    ('ER', 'Er', '◎ (double circle)', 'howevEr'),
    ('IC', 'Ic', '✱', 'not in the text'),
    ('MULT', '(double letter)', 'circle with a vertical ("multiple letters in a row")', 'not in the text: doubled letters are written once'),
    ('.', 'word break', 'dot', '"9 , ·  between words"'),
    (',', 'comma', 'a small 9', ''),
    ('#', 'full stop', 'crossed W ("the w like symbol")', 'often a dark blot in the photos'),
    ("'", 'apostrophe', 'hook', "wan's"),
    ('~', 'column filler', 'wavy vertical line', 'fills a column after its last word'),
    ('3', 'numeral 3', 'Ⅲ between bars', 'the key\'s "Numbers:" list is cut off'),
    ('0', 'numeral 0', '人 on a stem', ''),
]
SAME = {'I': 'E', 'U': 'O', 'W': 'L', 'OW': 'OU'}


def base(tok):
    t = tok.rstrip('?')
    return SAME.get(t, t)


cnt = Counter(base(t) for col in COLS for t in col if t not in ('_',))
KEYROWS = [dict(code=c, letter=l, form=f, note=n, count=cnt.get(c, 0)) for c, l, f, n in KEY]
UNCERTAIN = [(i + 1, j + 1, t) for i, col in enumerate(COLS) for j, t in enumerate(col) if t.endswith('?') or t == '_']

DATA = dict(cols=COLS, gloss=GLOSS, sentences=[dict(a=a, b=b, ph=p, en=e) for a, b, p, e in SENTENCES],
            geom=GEOM, key=KEYROWS)

ntok = sum(1 for col in COLS for t in col if t not in ('.', ',', '#', "'", '~', '_'))
nunc = sum(1 for col in COLS for t in col if t.endswith('?'))

# ------------------------------------------------------------------ page
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>"Made a lil challenge for you guys" — u/djolll's Anterkushian script: "Origin of all", a creation myth</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#7b3f8c;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --bad:#b42318;--glyph:#1d2b6b;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#d7a6e4;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;
  --bad:#f08a80;--glyph:#9fb4ff}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1120px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:21px;margin:0 0 10px}
h3{font-size:16px;margin:18px 0 6px}
section{margin-top:42px}
a{color:var(--blue)}
.sub{color:var(--muted);font-size:14px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13.5px;font-family:var(--mono)}
nav.toc{margin-top:18px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;font-size:14px}
nav.toc ol{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}
@media (max-width:700px){nav.toc ol{columns:1}}
.answer{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 20px;font:17px/1.75 Georgia,"Times New Roman",serif}
.answer p{margin:6px 0}
.ph{font:italic 15px/1.7 Georgia,serif;color:var(--muted)}
.cn{background:var(--warn-soft);border-left:4px solid var(--warn);padding:10px 14px;border-radius:4px;font-size:14px;margin-top:16px}
.ok{background:var(--good-soft);border-left:4px solid var(--good);padding:10px 14px;border-radius:4px;font-size:14px;margin-top:16px}
table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}
th,td{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em;vertical-align:bottom}
tr:last-child td{border-bottom:0}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td.code{font:600 13px var(--mono);color:var(--accent);white-space:nowrap}
td.lt{font-weight:700;white-space:nowrap}
tr.absent td{color:var(--muted)}
svg.gl{vertical-align:middle;color:var(--glyph);overflow:visible}
svg.gl path,svg.gl circle.s,svg.gl ellipse{fill:none;stroke:currentColor;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}
svg.gl circle.f{fill:currentColor;stroke:none}
svg.gl text{fill:currentColor;font:700 22px var(--mono);text-anchor:middle}
svg.gl.unc{color:var(--warn)}
svg.gl.dim{opacity:.35}
.tokrow{display:flex;flex-wrap:wrap;gap:2px 4px;align-items:flex-end}
.tk{display:inline-flex;flex-direction:column;align-items:center;line-height:1}
.tk .c{font:10px var(--mono);color:var(--muted);margin-top:1px}
.tk.unc .c{color:var(--warn);font-weight:700}
.viewer{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:14px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px}
@media (max-width:860px){.viewer{grid-template-columns:1fr}}
.vbar{display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-size:14px;margin:0 4px 8px;grid-column:1/-1}
.vwrap{position:relative;overflow:hidden;border-radius:6px}
.vwrap img{display:block;width:100%;height:auto}
.vwrap svg{position:absolute;left:0;top:0;width:100%;height:100%}
.vwrap polygon{fill:transparent;stroke:#d62828;stroke-width:5;opacity:.0;cursor:pointer}
.vwrap.bands polygon{opacity:.55}
.vwrap polygon.hl{opacity:1;fill:rgba(255,214,0,.28)}
.vwrap text{font:700 46px var(--mono);fill:#c1121f;paint-order:stroke;stroke:#fff;stroke-width:12px;pointer-events:none;text-anchor:middle}
.vwrap:not(.nums) text{display:none}
.vinfo{font-size:14px}
.vinfo .colglyphs{display:flex;flex-direction:column;align-items:flex-start;gap:0;float:left;margin-right:14px;padding:4px 8px;background:var(--soft);border-radius:6px}
.vinfo .colglyphs .tk{flex-direction:row;gap:6px}
.vinfo .colglyphs .tk .c{font-size:11px;min-width:30px;text-align:left}
.vinfo h3{margin-top:2px}
.recon{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px;overflow-x:auto}
.recon svg .cellbg{fill:transparent}
.recon svg .cellbg.unc{fill:var(--warn-soft)}
.recon svg .cellbg.hl{fill:#fde68a}
.recon svg text.cn{font:9px var(--mono);fill:var(--muted);text-anchor:middle}
#tip{position:fixed;pointer-events:none;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:5px 9px;font-size:13px;box-shadow:0 2px 10px rgba(0,0,0,.15);display:none;z-index:10;max-width:420px}
.tool{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-top:12px}
.tool textarea{width:100%;font:14px/1.5 var(--mono);padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
.tool .row{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:8px 0;font-size:14px}
.tool input[type=number]{width:70px}
.tool button{font:inherit;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--soft);color:var(--ink);cursor:pointer}
.out{background:var(--soft);border-radius:6px;padding:8px 10px;font:14px/1.6 var(--mono);white-space:pre-wrap;word-break:break-word;min-height:2em}
.kbd{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.kbd button{display:inline-flex;flex-direction:column;align-items:center;padding:2px 4px;min-width:38px}
.kbd button span{font:10px var(--mono);color:var(--muted)}
.encsvg{overflow-x:auto;margin-top:8px}
.photos{display:flex;gap:10px;flex-wrap:wrap}
.photos figure{margin:0;flex:1 1 280px}
.photos img{width:100%;border:1px solid var(--line);border-radius:6px}
.photos figcaption{font-size:13px;color:var(--muted)}
ul.tight li{margin:3px 0}
</style></head><body>
<div id="tip"></div>
<header>
<h1>"Made a lil challenge for you guys": the creation myth "Origin of all" in u/djolll's Anterkushian script</h1>
<div class="sub">r/codes, 13 November 2019 · <a href="https://www.reddit.com/r/codes/comments/dvoiw9/made_a_lil_challenge_for_you_guys_ill_give_you/">reddit.com/r/codes/comments/dvoiw9</a> · report written 2026-12-29</div>
<div class="status">SOLVED: read with the key the poster published a day later (last two columns partly uncertain)</div>
<nav class="toc"><b>Contents</b><ol>
<li><a href="#decrypt">The decrypt</a></li>
<li><a href="#post">The post and the people</a></li>
<li><a href="#script">How the script works</a></li>
<li><a href="#key">The key (full table)</a></li>
<li><a href="#viewer">Interactive photo (visualizer)</a></li>
<li><a href="#recon">The page redrawn from the transcription</a></li>
<li><a href="#trans">Column-by-column transcription</a></li>
<li><a href="#unc">Uncertain readings and slips</a></li>
<li><a href="#how">How it was solved</a></li>
<li><a href="#tools">Encoder / decoder</a></li>
<li><a href="#gen">Cipher type and the generator collection</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>
</header>
<main>

<section id="decrypt"><h2>1. The decrypt</h2>
<p>The page is headed <i>"Origin of all (excerpt) translated to modern Ahhi (original) 3000 BA"</i>. It is a creation myth for the
poster's invented "Celanic religion", written in his "Anterkushian REWORK" alphabet for the fictional language Ahhi. The English underneath
is spelled by sound with Serbian Latin letters (j = y, š = sh, ž = zh, dž = j), and many vowels before r are dropped (<i>wandrd, wrld, frst</i>).</p>
<div class="answer" id="answer"></div>
<p class="small muted">Grey italics: the writer's spelling, read off the glyphs (where one glyph stands for e/i, o/u or l/w, the letter is chosen
from context, as the poster did in his own transcription of the first sentence). [?] marks words not read with confidence.
Of __NTOK__ letter glyphs, __NUNC__ are uncertain, nearly all in the out-of-focus right edge of the page (columns 26-27).</p>
<div class="ok">The poster's own transcription of the first sentence, <i>"In the praymortial darknes of the voyd, ounly wan soul wandrd eymlesly
for kauntles ages."</i>, matches columns 1-3 glyph for glyph.</div>
</section>

<section id="post"><h2>2. The post and the people</h2>
<ul class="tight">
<li><b>Post</b>: <a href="https://www.reddit.com/r/codes/comments/dvoiw9/made_a_lil_challenge_for_you_guys_ill_give_you/">"Made a lil challenge for you guys. I'll give you the key if you ask in the comments, but for now just now thats its written in phoneticised English. For instance "ok" is spelled "okej", "hello" is spelled "helou" and "encryption" is spelled "enkripšn". Lastly, some letter combos are written as 1 let[ter]"</a>
by <b>u/djolll</b>, 2019-11-13 07:59 UTC (photo <a href="https://i.redd.it/yl9oghn4uey31.jpg">i.redd.it/yl9oghn4uey31.jpg</a>).</li>
<li><b>u/djolll</b> (comment <a href="https://www.reddit.com/r/codes/comments/dvoiw9/comment/f7dvhrl/">f7dvhrl</a>): "Written top down!!! The w like symbol is a full stop, the dots and commas are between all words. I'll transcribe the first sentence. "In the praymortial darknes of the voyd, ounly wan soul wandrd eymlesly for kauntles ages." L and w, e and i, and o and u are spelled the same, ey, ay, st, ow, ie, iey, ic, ty, ly, ou, or, and the, all have their own letters …" with an edit about the Slavic phonetics (j = Y as in Yugoslavia, š = sh) and "the mystery of the Celanic religion".</li>
<li><b>u/WisteriaKitsune</b> pointed out that "Š" only exists in some Slavic languages; u/djolll replied that he is Slavic and made the script "to be the official script for a fictional country i made as well as a fun thing to decypher".</li>
<li><b>u/BilliAlpha</b> asked for a better picture; u/djolll posted it twice, <a href="https://www.reddit.com/r/codes/comments/dvu560/">dvu560</a> and <a href="https://www.reddit.com/r/codes/comments/dvu5a0/">dvu5a0</a> "Hope this pic is better" (same photo, <a href="https://i.redd.it/pyogz76ichy31.jpg">pyogz76ichy31.jpg</a> = ox1iypojchy31.jpg), 2019-11-13 16:25 UTC.</li>
<li><b>The key</b>: <a href="https://www.reddit.com/r/codes/comments/dwefur/">dwefur "Here ya go folks, the solution"</a>, 2019-11-14 19:26 UTC (<a href="https://i.redd.it/yczbgswqdpy31.jpg">yczbgswqdpy31.jpg</a>), with the comment "a- i with dot, b- cup shape, v- m with dots, g- u on n and so on … google serbian latin for help with letters such as đ, dž, š".</li>
<li>Other comments: u/my_name_gym, u/jskill123456789, u/trexeraaids, u/I_Mod_Things ("scan it?"), u/Centerdriven, u/ehulinsky. Nobody posted a decipherment; this report is the first full reading we know of.</li>
<li>Thread data came from the PullPush archive (api.pullpush.io); the saved Reddit page is in the user's downloads.</li>
</ul>
<div class="photos">
<figure><a href="source/yl9oghn4uey31.jpg"><img src="source/yl9oghn4uey31.jpg" alt="original photo"></a><figcaption>The posted photo (3000×4000)</figcaption></figure>
<figure><a href="source/pyogz76ichy31.jpg"><img src="source/pyogz76ichy31.jpg" alt="better photo"></a><figcaption>The "better pic" (sharper on the left, blurrier on the right)</figcaption></figure>
<figure><a href="source/key_rotated.jpg"><img src="source/key_rotated.jpg" alt="key"></a><figcaption>The key, "Anterkushian REWORK — Newer version, used in Ahhi" (turned upright)</figcaption></figure>
</div>
</section>

<section id="script"><h2>3. How the script works</h2>
<ul class="tight">
<li><b>Direction</b>: top-down columns, columns from left to right, on squared paper (one glyph per square). The page has 27 columns of about 35 squares.</li>
<li><b>Words</b>: a dot (sometimes a comma, drawn as a small 9) between words; the crossed-W "w like symbol" ends a sentence and takes the place of the dot.</li>
<li><b>Column ends</b>: a word never breaks across columns. If the next word does not fit, the column gets a dot and the rest is filled with wavy lines.</li>
<li><b>Merged letters</b>: e and i share a glyph, o and u share a glyph, l and w share a glyph.</li>
<li><b>Ligature glyphs</b>: th / the (þ), ey, ay, oy, iey, ow / ou, st, ly, ty, er, or, ic, gr. "The" is usually þ alone.</li>
<li><b>Spelling</b>: English spelled by sound in Serbian Latin (j = y, š, ž, dž), with dropped vowels (frst, evn, wrld, skeltons, enlnd) and doubled letters written once (darknes, selfles).</li>
</ul>
<div class="tool"><b>Glyph anatomy.</b> The drawings used in this report are tracings of the key's forms, not the writer's hand:
<div class="tokrow" id="anat" style="margin-top:8px"></div></div>
</section>

<section id="key"><h2>4. The key (full table)</h2>
<p>Every entry of the key photo, in its order, with the number of times it occurs on the page.</p>
<table id="keytab"><thead><tr><th>Glyph</th><th>Code</th><th>Letter(s)</th><th>As drawn</th><th class="n">On page</th><th>Note</th></tr></thead><tbody></tbody></table>
</section>

<section id="viewer"><h2>5. Interactive photo (visualizer)</h2>
<p>Hover over (or tap) a column of the photo to see its transcription, the writer's spelling and the English. The column outlines were
fitted by hand to the photo (the page curls, so they are approximate near the bottom).</p>
<div class="viewer">
<div class="vbar"><label><input type="checkbox" id="vb" checked> column outlines</label>
<label><input type="checkbox" id="vn" checked> column numbers</label>
<span class="muted small">or step: <button id="vprev">◀</button> <button id="vnext">▶</button></span></div>
<div class="vwrap bands nums" id="vwrap"><img src="source/yl9oghn4uey31.jpg" alt="page"><svg viewBox="0 0 3000 4000" id="vsvg"></svg></div>
<div class="vinfo" id="vinfo"><p class="muted">Pick a column.</p></div>
</div>
</section>

<section id="recon"><h2>6. The page redrawn from the transcription</h2>
<p>The transcription drawn back into a 27×35 grid in the same layout as the page (columns top-down, left to right). Compare it with the photo;
amber squares are uncertain readings. Hover a square for its reading.</p>
<div class="recon" id="reconbox"></div>
</section>

<section id="trans"><h2>7. Column-by-column transcription</h2>
<p>Codes as in the key table (E/I, O/U, L/W and OU/OW are written by context but are one glyph each); <code>.</code> word dot,
<code>,</code> comma, <code>#</code> full stop, <code>~</code> filler to the bottom, <code>_</code> erased or empty square, <code>?</code> uncertain.
Plain text: <a href="transcription.txt">transcription.txt</a>.</p>
<table id="transtab"><thead><tr><th class="n">Col</th><th>Glyphs</th><th>Writer's spelling</th><th>English</th></tr></thead><tbody></tbody></table>
</section>

<section id="unc"><h2>8. Uncertain readings and slips</h2>
<ul class="tight">
<li><b>Columns 26-27</b> (the right edge) are out of focus in both photos and partly cut by the page edge. Solid: <i>gev tu … grenteng þem</i> (gave to … granting them),
<i>end</i> (and) and <i>wršep</i> (worship, P read from a blurred X-over-∩). Not solid: the three short words after <i>gev tu</i> (B?_ESTS, OD, OON: "beasts"
fits the first, the other two may be names), and <i>et þen st sale</i>.</li>
<li><b>Column 25</b> ends with <i>sowl, h</i>: the H glyph alone, probably "he" with the E left out.</li>
<li><b>Writer's slips</b> (glyphs clear, spelling odd): <i>kompleked</i> for completed (K for T), <i>formend</i> (formed), <i>ef</i> for "of" in column 4
(E and O differ only by a small loop, so this may also be our misreading), <i>Þenan</i> (then; the -an is unexplained), <i>kreeyt / krieyt / kreyt</i> (create, three spellings),
<i>vižn / vežn</i> (vision).</li>
<li><b>Erased squares</b> (left empty or rubbed out): column 1 row 11 (inside praymor_tial), column 5 row 8 (krey_t), column 21 (_stel), column 23 (_anevenly), column 26 (b_ests).</li>
<li><b>Z</b> is often written as a bare X or a single slash; <b>#</b> often shows as a dark blot.</li>
</ul>
<table id="unctab"><thead><tr><th class="n">Col</th><th class="n">Row</th><th>Reading</th></tr></thead><tbody></tbody></table>
</section>

<section id="how"><h2>9. How it was solved</h2>
<ol>
<li><b>Thread.</b> The post, the three follow-up posts (two copies of a better photo and the key) and all comments were pulled from PullPush; the
Arctic Shift API was down. The poster's comment gives the direction, the punctuation and a crib (the first sentence); the key post gives every glyph.</li>
<li><b>Geometry.</b> Both photos are 3000×4000, taken at an angle, with the page curling at the bottom right. The 27 columns were located on the top row of
both photos and a straight centre line was fitted to each one (top point plus bottom point; the right-hand columns were re-measured at the page edge).
Automatic grid detection (projection peaks, Hough lines) failed because of the curl and a crease, so the fit was done by eye.</li>
<li><b>Enhancement.</b> Background subtraction (the page blurred with a 25-30 px Gaussian, minus the image, times 2.5-4) with mild unsharp masking, then
perspective-warped strips of one to five columns cut along the fitted lines, at 1.4-2.8× zoom, from both photos.</li>
<li><b>Reading.</b> Each column was read top-down against the key; the crib fixed the ligature glyphs, and the reading was checked word by word against
the meaning (the text is a body-of-the-god creation myth: skin to soil, bones to mountains, eyes to sky, blood to seas, hair to forests …), which settled most
blurred glyphs on the right. Ambiguous squares were re-read at higher zoom in the other photo.</li>
<li><b>Checks.</b> Every column ends at a word boundary (dot plus filler, or a word on the last square), 33-35 squares per column; the redrawn page (section 6)
lines up with the photo.</li>
</ol>
</section>

<section id="tools"><h2>10. Encoder / decoder</h2>
<div class="tool"><b>Encoder.</b> Type English in the writer's style (phonetic, Serbian Latin letters allowed: š ž č ć đ dž lj nj) or plain English.
Ligatures are matched longest first (iey, th, st, ey, ay, oy, ow/ou, ly, ty, er, ic, or, gr); i→E, u→O, w→L, y→J, q→K, x→KS; spaces become dots,
commas commas, . ! ? the full stop.
<textarea id="encin" rows="3">In the praymortial darknes of the voyd, ounly wan soul wandrd eymlesly for kauntles ages.</textarea>
<div class="row"><label>Column height <input type="number" id="encrows" value="35" min="4" max="80"></label>
<button id="encgo">Encode</button></div>
<div class="out" id="encout"></div>
<div class="encsvg" id="encsvg"></div></div>
<div class="tool"><b>Decoder.</b> Paste codes (space-separated; columns on separate lines or split by <code>|</code>; lines may start with <code>C01:</code>), or click glyphs below.
<textarea id="decin" rows="3">I N . TH . P R AY M OR _ T I A L . D A R K N E S . O F . TH . V OY D . ~</textarea>
<div class="row"><button id="decgo">Decode</button> <button id="decall">Load the whole page</button> <button id="decclr">Clear</button></div>
<div class="out" id="decout"></div>
<div class="kbd" id="kbd"></div></div>
</section>

<section id="gen"><h2>11. Cipher type and the generator collection</h2>
<p><b>Type</b>: invented script (a symbol alphabet) for phonetically respelled English, with ligature glyphs for 13 digraphs, three merged letter pairs, and a
top-down column layout whose columns end at word breaks with filler. The cipher generator in
<code>kryptos/ciphers/cipher-generator</code> had plain symbol alphabets and a syllable-block script, but nothing with ligature glyphs, merged letters or the
column layout, so it now has <b>Ligature Glyph Script in Columns (merged letters, top-down)</b> (<code>coll_ligature_glyph_columns</code>): the writer's table
as look-alike characters or a keyed table, a column height, and transcription by columns (reading order) or by rows (the page copied left to right). The
respelling by sound is not modelled (the generator excludes phonetic alphabets). Test vectors include this page's column 2.
The collection survey (<a href="../collection-cipher-types/index.html">collection-cipher-types</a>) lists it under the new slug <code>new:ligature-glyph-script</code>.</p>
</section>

<section id="files"><h2>12. Files</h2>
<ul class="tight">
<li><a href="transcription.txt">transcription.txt</a>: the token transcription, one line per column.</li>
<li><a href="build_report.py">build_report.py</a>: builds this page from the transcription (data, glyph drawings, viewer and tools are inside the page).</li>
<li><code>source/</code>: the three photos (<a href="source/yl9oghn4uey31.jpg">original</a>, <a href="source/pyogz76ichy31.jpg">better pic</a>,
<a href="source/yczbgswqdpy31.jpg">key</a>, <a href="source/key_rotated.jpg">key upright</a>) and the thread JSON from PullPush.</li>
<li><code>work/</code>: the image scripts (enh.py / enh2.py background-subtraction crops; strip2.py, ostrip.py, zc.py, zcb.py, colx.py, coltile.py, tile.py
perspective-warped column strips for the two photos).</li>
</ul>
</section>
<p class="small muted" style="margin:40px 0 30px">Cipher and photos by u/djolll (2019). Transcription, translation and tools: this report.</p>
</main>
<script>
const DATA = __DATA__;
// ---------------------------------------------------------------- glyph drawings (viewBox 0 0 40 50)
const P = (d) => `<path d="${d}"/>`, DOT = (x, y, r) => `<circle class="f" cx="${x}" cy="${y}" r="${r || 2.7}"/>`,
  CIR = (x, y, r) => `<circle class="s" cx="${x}" cy="${y}" r="${r}"/>`, ELL = (x, y, rx, ry) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}"/>`;
const HG = 'M10 5C10 25 30 25 30 5M10 45C10 25 30 25 30 45';
const EGL = 'M16 6V42M10 13H22M16 20C28 14 34 24 32 32C30 42 22 44 16 40';
const FH = 'M10 6L20 20L30 6M20 20V25M8 44C8 24 32 24 32 44';
const TT = 'M20 27C11 19 13 6 20 6C27 6 29 19 20 27L11 44H29Z';
const SS = 'M29 11C25 5 11 5 11 15C11 25 29 23 29 34C29 45 13 45 10 38';
const ARW = 'M16 13V2M11 7L16 2L21 7';
const G = {
  A: P('M20 6V44') + DOT(28, 25),
  B: P('M8 11H32M12 11C12 44 28 44 28 11'),
  V: P('M7 37L13 9L20 28L27 9L33 37') + DOT(14, 45) + DOT(26, 45),
  G: P(HG),
  D: P(HG) + DOT(20, 13) + DOT(20, 38),
  DJ: P('M20 25C8 25 8 5 20 5C32 5 32 25 20 25C6 25 6 45 20 45C34 45 34 25 20 25') + DOT(20, 15) + DOT(20, 35),
  E: P(EGL),
  O: P('M16 6V36M10 13H22M16 20C28 14 34 24 32 32C30 42 22 44 18 42') + CIR(14, 41, 4),
  ZH: P('M20 6V44M7 22H33'),
  Z: P('M9 8L31 42M31 8L9 42') + DOT(5, 25) + DOT(35, 25),
  J: P('M8 38L20 9L32 38') + DOT(15, 45) + DOT(25, 45),
  K: P('M20 46V5M12 14L20 5L28 14M10 27H30'),
  L: ELL(20, 25, 15, 9) + P('M5 25H35'),
  LJ: ELL(20, 25, 15, 9) + P('M5 25H35M20 13V37'),
  M: P('M13 5V43M13 23C31 15 32 43 13 41'),
  N: ELL(20, 24, 16, 10) + P('M6 26C14 32 26 32 34 26M15 31L13 34M25 31L27 34'),
  NJ: ELL(20, 24, 16, 10) + P('M6 26C14 32 26 32 34 26M20 8V40'),
  P: P('M10 5L30 24M30 5L10 24M8 45C8 25 32 25 32 45'),
  R: P('M10 7L30 43M30 7L10 43M5 20V30M35 20V30'),
  S: P(SS),
  T: P(TT),
  TJ: P(TT) + DOT(33, 8),
  F: P(FH) + DOT(20, 38),
  H: P(FH + 'M5 48H35'),
  C: P('M20 45V22C20 5 32 6 30 14C29 20 23 22 20 24'),
  CH: P('M20 45V22C20 5 32 6 30 14C29 20 23 22 20 24M11 33H29'),
  DZH: P('M20 7V45M8 9C8 29 32 29 32 9M13 45H27'),
  SH: P(SS + 'M20 1V49'),
  GR: P('M10 3C10 25 30 25 30 3M10 47C10 25 30 25 30 47') + CIR(20, 25, 3),
  TH: P('M14 4V46M14 13C34 11 34 35 14 34M6 24H24'),
  TH2: CIR(20, 15, 9) + P('M20 24V46M11 36H29'),
  AY: P('M20 5V45M7 26L20 9L33 26'),
  OY: P('M20 14V2M14 8L20 2L26 8') + CIR(20, 23, 7) + P('M27 23C27 38 23 44 14 45'),
  EY: P(ARW + 'M16 13V44M16 24C28 18 34 28 32 35C30 44 22 46 16 43'),
  IEY: P('M20 18V2M14 8L20 2L26 8') + CIR(20, 32, 11),
  LY: P('M3 25C12 12 28 12 37 25C28 38 12 38 3 25') + DOT(20, 25, 3.5),
  OU: P('M20 4V46') + DOT(20, 15, 3.8) + DOT(20, 35, 3.8),
  OR: P('M8 40C8 17 32 17 32 40M4 40H36M20 47V5M14 11L20 5L26 11'),
  ST: P('M20 6L10 36C16 42 24 31 31 37Z') + '<path d="M20 12L14 32L25 32Z" style="fill:currentColor;stroke:none"/>',
  TY: P('M13 27C6 19 8 8 13 8C18 8 20 19 13 27L6 44H20ZM25 12C25 27 37 27 37 12M31 12V45'),
  ER: CIR(20, 25, 14) + CIR(20, 25, 6),
  IC: P('M20 5V45M6 13L34 37M34 13L6 37'),
  MULT: CIR(20, 25, 13) + P('M20 6V44'),
  '.': DOT(20, 25, 3.4),
  ',': P('M24 19C24 13 16 13 16 19C16 25 24 25 24 19C24 31 21 37 15 40'),
  "'": P('M18 10C26 12 26 20 19 25'),
  '#': P('M4 13L11 39L20 20L29 39L36 13M3 23H37M3 30H37'),
  '~': P('M20 1C29 9 11 17 20 25C29 33 11 41 20 49'),
  '_': '<rect x="7" y="8" width="26" height="34" rx="3" style="fill:none;stroke:currentColor;stroke-width:1.5;stroke-dasharray:3 3;opacity:.6"/>',
  '3': P('M8 7H32M8 43H32M14 7V43M20 7V43M26 7V43'),
  '0': P('M20 4V24M8 42C11 31 15 24 20 24C25 24 29 31 32 42'),
};
const SAME = { I: 'E', U: 'O', W: 'L', OW: 'OU' };
const baseOf = (t) => { const b = t.replace(/\?$/, ''); return SAME[b] || b; };
function glyph(tok, h, extra) {
  const b = baseOf(tok), unc = /\?$/.test(tok);
  const inner = G[b] || `<text x="20" y="33">${b.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</text>`;
  const w = h * 0.8;
  return `<svg class="gl${unc ? ' unc' : ''}${extra ? ' ' + extra : ''}" width="${w.toFixed(1)}" height="${h}" viewBox="0 0 40 50">${inner}</svg>`;
}
// token -> writer's letters
const PH = { TH: 'þ', TH2: 'þ', SH: 'š', ZH: 'ž', CH: 'č', TJ: 'ć', DJ: 'đ', DZH: 'dž', LJ: 'lj', NJ: 'nj', MULT: '²', _: '' };
function tokText(t) {
  const b = t.replace(/\?$/, '');
  if (b in PH) return PH[b];
  if (b === '.' || b === '~') return ' ';
  if (b === ',') return ', ';
  if (b === '#') return '. ';
  if (b === "'") return "'";
  return b.toLowerCase();
}
function colText(col) {
  let s = '';
  for (const t of col) s += tokText(t);
  return s.replace(/\s+/g, ' ').replace(/ ([,.])/g, '$1').trim();
}
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const tip = document.getElementById('tip');
function showTip(e, h) { tip.innerHTML = h; tip.style.display = 'block'; tip.style.left = Math.min(e.clientX + 14, innerWidth - 430) + 'px'; tip.style.top = (e.clientY + 14) + 'px'; }
function hideTip() { tip.style.display = 'none'; }

// ---------------------------------------------------------------- decrypt
document.getElementById('answer').innerHTML = DATA.sentences.map((s) =>
  `<p>${esc(s.en)}<br><span class="ph">${esc(s.ph)}</span> <span class="small muted">(cols ${s.a}-${s.b})</span></p>`).join('');

// ---------------------------------------------------------------- anatomy strip
document.getElementById('anat').innerHTML = ['E', 'O', 'L', 'TH', 'ST', 'OU', 'EY', 'AY', 'GR', '.', ',', '#', '~'].map((c) =>
  `<span class="tk">${glyph(c, 40)}<span class="c">${esc(c)}</span></span>`).join('');

// ---------------------------------------------------------------- key table
document.querySelector('#keytab tbody').innerHTML = DATA.key.map((k) =>
  `<tr class="${k.count ? '' : 'absent'}"><td>${glyph(k.code, 34)}</td><td class="code">${esc(k.code)}</td><td class="lt">${esc(k.letter)}</td>
   <td>${esc(k.form)}</td><td class="n">${k.count}</td><td class="small">${esc(k.note)}</td></tr>`).join('');

// ---------------------------------------------------------------- transcription table
function tokRow(col, h) {
  return '<div class="tokrow">' + col.map((t) => `<span class="tk${/\?$/.test(t) ? ' unc' : ''}">${glyph(t, h)}<span class="c">${esc(t)}</span></span>`).join('') + '</div>';
}
document.querySelector('#transtab tbody').innerHTML = DATA.cols.map((col, i) =>
  `<tr><td class="n">${i + 1}</td><td>${tokRow(col, 24)}</td><td class="ph">${esc(colText(col))}</td><td class="small">${esc(DATA.gloss[i])}</td></tr>`).join('');

// ---------------------------------------------------------------- uncertain list
const unc = [];
DATA.cols.forEach((col, i) => col.forEach((t, j) => { if (/\?$/.test(t) || t === '_') unc.push([i + 1, j + 1, t]); }));
document.querySelector('#unctab tbody').innerHTML = unc.map(([c, r, t]) =>
  `<tr><td class="n">${c}</td><td class="n">${r}</td><td>${glyph(t, 22)} <code>${esc(t)}</code> <span class="small muted">in “${esc(colText(DATA.cols[c - 1]).split(' ').slice(0, 40).join(' ').slice(0, 90))}…”</span></td></tr>`).join('');

// ---------------------------------------------------------------- viewer
const vsvg = document.getElementById('vsvg'), vwrap = document.getElementById('vwrap');
const gx = (c, y) => { const g = DATA.geom[c]; return g[0] + (g[2] - g[0]) * (y - g[1]) / (g[3] - g[1]); };
const Y0 = 700, Y1 = 3930;
function bx(c, y, side) { // boundary between columns
  if (side < 0) return c === 0 ? gx(0, y) - (gx(1, y) - gx(0, y)) / 2 : (gx(c - 1, y) + gx(c, y)) / 2;
  return c === 26 ? gx(26, y) + (gx(26, y) - gx(25, y)) / 2 : (gx(c, y) + gx(c + 1, y)) / 2;
}
let vs = '';
for (let c = 0; c < 27; c++) {
  const pts = [[bx(c, Y0, -1), Y0], [bx(c, Y0, 1), Y0], [bx(c, Y1, 1), Y1], [bx(c, Y1, -1), Y1]];
  vs += `<polygon data-c="${c}" points="${pts.map((p) => p[0].toFixed(0) + ',' + p[1]).join(' ')}"/>`;
  vs += `<text x="${gx(c, 650).toFixed(0)}" y="${c % 2 ? 690 : 640}">${c + 1}</text>`;
}
vsvg.innerHTML = vs;
let cur = -1;
function pick(c) {
  cur = c;
  vsvg.querySelectorAll('polygon').forEach((p) => p.classList.toggle('hl', +p.dataset.c === c));
  const col = DATA.cols[c];
  const glyphs = '<div class="colglyphs">' + col.map((t) => `<span class="tk${/\?$/.test(t) ? ' unc' : ''}">${glyph(t, 19)}<span class="c">${esc(t)}</span></span>`).join('') + '</div>';
  const sents = DATA.sentences.filter((s) => s.a <= c + 1 && s.b >= c + 1).map((s) => `<li>${esc(s.en)}</li>`).join('');
  document.getElementById('vinfo').innerHTML = `${glyphs}<h3>Column ${c + 1}</h3><p class="ph">${esc(colText(col))}</p><p>${esc(DATA.gloss[c])}</p>
    <p class="small muted">Sentence(s) running through this column:</p><ul class="small">${sents}</ul><div style="clear:both"></div>`;
  reconHL(c);
}
vsvg.addEventListener('mouseover', (e) => { const p = e.target.closest('polygon'); if (p) pick(+p.dataset.c); });
vsvg.addEventListener('click', (e) => { const p = e.target.closest('polygon'); if (p) pick(+p.dataset.c); });
document.getElementById('vb').onchange = (e) => vwrap.classList.toggle('bands', e.target.checked);
document.getElementById('vn').onchange = (e) => vwrap.classList.toggle('nums', e.target.checked);
document.getElementById('vprev').onclick = () => pick(cur <= 0 ? 26 : cur - 1);
document.getElementById('vnext').onclick = () => pick(cur >= 26 ? 0 : cur + 1);

// ---------------------------------------------------------------- reconstruction
const CW = 30, CH = 34, ROWS = 35;
function layoutCols(cols) { // expand trailing '~' to fill the column
  return cols.map((col) => { const out = []; for (const t of col) { if (t === '~') { while (out.length < ROWS) out.push('~'); break; } out.push(t); } return out; });
}
function gridSVG(cols, rows, id) {
  const W = cols.length * CW + 20, H = rows * CH + 26;
  let s = `<svg ${id ? 'id="' + id + '"' : ''} width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" style="color:var(--glyph)">`;
  cols.forEach((col, c) => {
    s += `<text class="cn" x="${10 + c * CW + CW / 2}" y="12">${c + 1}</text>`;
    col.forEach((t, r) => {
      const x = 10 + c * CW, y = 18 + r * CH;
      s += `<rect class="cellbg${/\?$/.test(t) ? ' unc' : ''}" data-c="${c}" data-r="${r}" x="${x}" y="${y}" width="${CW}" height="${CH}"/>`;
      const b = baseOf(t), inner = G[b] || `<text x="20" y="33">${esc(b)}</text>`;
      s += `<svg class="gl${t === '~' ? ' dim' : ''}${/\?$/.test(t) ? ' unc' : ''}" x="${x + 3}" y="${y + 2}" width="${CW - 6}" height="${CH - 4}" viewBox="0 0 40 50" style="pointer-events:none">${inner}</svg>`;
    });
  });
  return s + '</svg>';
}
const RC = layoutCols(DATA.cols);
document.getElementById('reconbox').innerHTML = gridSVG(RC, ROWS, 'reconsvg');
const rsvg = document.getElementById('reconsvg');
rsvg.addEventListener('mousemove', (e) => {
  const r = e.target.closest('rect.cellbg'); if (!r) { hideTip(); return; }
  const c = +r.dataset.c, row = +r.dataset.r, t = RC[c][row];
  showTip(e, `col ${c + 1}, row ${row + 1}: <code>${esc(t)}</code><br><i>${esc(colText(DATA.cols[c]))}</i>`);
});
rsvg.addEventListener('mouseleave', hideTip);
function reconHL(c) { rsvg.querySelectorAll('rect.cellbg').forEach((r) => r.classList.toggle('hl', +r.dataset.c === c)); }

// ---------------------------------------------------------------- encoder
const LIGS = ['iey', 'dž', 'lj', 'nj', 'th', 'st', 'ey', 'ay', 'oy', 'ow', 'ou', 'ly', 'ty', 'er', 'ic', 'or', 'gr'];
const LIGCODE = { iey: 'IEY', 'dž': 'DZH', lj: 'LJ', nj: 'NJ', th: 'TH', st: 'ST', ey: 'EY', ay: 'AY', oy: 'OY', ow: 'OU', ou: 'OU', ly: 'LY', ty: 'TY', er: 'ER', ic: 'IC', or: 'OR', gr: 'GR' };
const LET = { a: 'A', b: 'B', c: 'C', 'č': 'CH', 'ć': 'TJ', d: 'D', 'đ': 'DJ', e: 'E', f: 'F', g: 'G', h: 'H', i: 'E', j: 'J', k: 'K', l: 'L', m: 'M', n: 'N', o: 'O',
  p: 'P', q: 'K', r: 'R', s: 'S', 'š': 'SH', t: 'T', u: 'O', v: 'V', w: 'L', x: 'K S', y: 'J', z: 'Z', 'ž': 'ZH', 'þ': 'TH', '0': '0', '3': '3' };
function wordTokens(w) {
  const out = []; let i = 0;
  while (i < w.length) {
    const lig = LIGS.find((l) => w.startsWith(l, i));
    if (lig) { out.push(LIGCODE[lig]); i += lig.length; continue; }
    const ch = w[i++];
    if (LET[ch]) out.push(...LET[ch].split(' '));
    else if (/[0-9]/.test(ch)) out.push(ch);
  }
  return out;
}
function encode(text, R) {
  const parts = text.toLowerCase().normalize('NFC').match(/[a-zščćđžþ0-9']+|[.!?]|,/g) || [];
  const words = []; // [tokens, separatorAfter]
  for (const p of parts) {
    if (/^[.!?]$/.test(p)) { if (words.length) words[words.length - 1][1] = '#'; continue; }
    if (p === ',') { if (words.length) words[words.length - 1][1] = ','; continue; }
    const toks = []; p.split("'").forEach((seg, k) => { if (k) toks.push("'"); toks.push(...wordTokens(seg)); });
    if (toks.length) words.push([toks, '.']);
  }
  const cols = []; let col = [];
  const flush = () => { while (col.length < R) col.push('~'); cols.push(col); col = []; };
  words.forEach(([t, sep], wi) => {
    if (col.length && col.length + t.length > R) flush();
    for (const tok of t) { if (col.length === R) flush(); col.push(tok); }
    const last = wi === words.length - 1;
    if (!last || sep === '#') { if (col.length === R) { if (sep !== '.') { flush(); col.push(sep); } else flush(); } else col.push(sep); }
  });
  if (col.length) flush();
  return cols;
}
function runEnc() {
  const R = Math.max(4, Math.min(80, +document.getElementById('encrows').value || 35));
  const cols = encode(document.getElementById('encin').value, R);
  document.getElementById('encout').textContent = cols.map((c, i) => `C${String(i + 1).padStart(2, '0')}: ` + c.join(' ').replace(/( ~)+$/, ' ~')).join('\n');
  document.getElementById('encsvg').innerHTML = gridSVG(cols, R);
}
document.getElementById('encgo').onclick = runEnc;
runEnc();

// ---------------------------------------------------------------- decoder
function decode(text) {
  const lines = text.split(/\n|\|/).map((l) => l.replace(/^\s*C\d+:\s*/i, '').trim()).filter(Boolean);
  let s = '';
  for (const l of lines) {
    const toks = l.split(/\s+/);
    for (const t of toks) s += tokText(t);
    if (!/[.,#~]\??$/.test(toks[toks.length - 1])) s += ' ';
  }
  return s.replace(/\s+/g, ' ').replace(/ ([,.])/g, '$1').trim();
}
const decin = document.getElementById('decin');
function runDec() { document.getElementById('decout').textContent = decode(decin.value); }
document.getElementById('decgo').onclick = runDec;
document.getElementById('decall').onclick = () => { decin.value = DATA.cols.map((c, i) => `C${String(i + 1).padStart(2, '0')}: ` + c.join(' ')).join('\n'); runDec(); };
document.getElementById('decclr').onclick = () => { decin.value = ''; runDec(); };
const KB = ['A', 'B', 'V', 'G', 'D', 'DJ', 'E', 'O', 'ZH', 'Z', 'J', 'K', 'L', 'LJ', 'M', 'N', 'NJ', 'P', 'R', 'S', 'T', 'TJ', 'F', 'H', 'C', 'CH', 'DZH', 'SH',
  'GR', 'TH', 'AY', 'OY', 'EY', 'IEY', 'LY', 'OU', 'OR', 'ST', 'TY', 'ER', 'IC', '.', ',', '#', "'", '~'];
document.getElementById('kbd').innerHTML = KB.map((c) => `<button data-c="${esc(c)}">${glyph(c, 26)}<span>${esc(c)}</span></button>`).join('');
document.getElementById('kbd').addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  decin.value = (decin.value.trim() ? decin.value.replace(/\s+$/, '') + ' ' : '') + b.dataset.c; runDec();
});
runDec();
pick(0);
</script>
</body></html>
'''

page = (PAGE.replace('__DATA__', json.dumps(DATA, ensure_ascii=False))
        .replace('__NTOK__', str(ntok)).replace('__NUNC__', str(nunc)))
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html', len(page), 'bytes;', ntok, 'letter glyphs,', nunc, 'uncertain;', len(UNCERTAIN), 'uncertain/blank cells')
