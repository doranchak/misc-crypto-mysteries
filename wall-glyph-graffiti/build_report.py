"""Build index.html + figures for the wall-glyph graffiti report (solved).
Run: /opt/homebrew/bin/python3.11 build_report.py
Uses img/photo.jpg (1200 px copy of the posted photo), img/glyphs/ (crops cut from the full-size photo)
and glyphs.py (glyph boxes in full-size pixel coordinates).
"""
import os, sys, html, collections
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glyphs import G

# ---------------- solution, aligned to the glyph positions ----------------
PLAIN = {1: ['MYSTERIES'], 2: ['ARE', 'BEHIND', 'THIS'], 3: ['WALL'], 4: ['DO', 'NOT', 'LOOK', 'BEHIND'],
         5: ['THE', 'WALL'], 6: ['ITS', 'SECRET'], 7: ['ITS', 'SUPPOSED'], 8: ['TO', 'BE'], 9: ['SECRET']}
WORDS = {1: [(1, 9)], 2: [(1, 3), (4, 9), (10, 13)], 3: [(1, 4)], 4: [(1, 2), (3, 5), (6, 9), (10, 15)],
         5: [(1, 3), (4, 7)], 6: [(1, 3), (4, 9)], 7: [(1, 3), (4, 10)], 8: [(1, 2), (3, 4)], 9: [(1, 6)]}
LETTER = {}
for ln, groups in WORDS.items():
    for (a, b), w in zip(groups, PLAIN[ln]):
        letters = ['S', 'U', 'P', 'P', 'O', 'SE', 'D'] if (ln, a) == (7, 4) else list(w)
        assert len(letters) == b - a + 1, (ln, w)
        for i, L in zip(range(a, b + 1), letters):
            LETTER[(ln, i)] = L
gl = {(g[0], g[1]): g for g in G}
assert set(LETTER) == set(gl), set(gl) ^ set(LETTER)
SLIPS = {(7, 6), (7, 7)}            # P written with the T glyph
DAMAGED = {(7, 9)}                  # plaster patch: S, E

# ---------------- figure: photo with every glyph labelled by its letter ----------------
photo = cv2.imread(os.path.join(HERE, 'img', 'photo.jpg'))
s = photo.shape[1] / 3024.0
X0, Y0, X1, Y1 = [int(v * s) for v in (520, 380, 2460, 2900)]
ann = cv2.resize(photo[Y0:Y1, X0:X1], None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC)
k = 1.6 * s
for (ln, i), L in LETTER.items():
    _, _, _, x0, y0, x1, y1 = gl[(ln, i)]
    p0 = (int((x0 * s - X0) * 1.6), int((y0 * s - Y0) * 1.6)); p1 = (int((x1 * s - X0) * 1.6), int((y1 * s - Y0) * 1.6))
    col = (0, 150, 255) if (ln, i) in SLIPS | DAMAGED else (60, 60, 230)
    cv2.rectangle(ann, p0, p1, col, 2)
    cv2.putText(ann, L, (p0[0] + 2, p0[1] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 5)
    cv2.putText(ann, L, (p0[0] + 2, p0[1] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (170, 40, 10), 2)
cv2.imwrite(os.path.join(HERE, 'img', 'annotated.jpg'), ann, [cv2.IMWRITE_JPEG_QUALITY, 86])

# ---------------- page data ----------------
def strip(ln):
    out = []
    for (a, b) in WORDS[ln]:
        cells = []
        for i in range(a, b + 1):
            L = LETTER[(ln, i)]
            cls = 'slip' if (ln, i) in SLIPS else ('dmg' if (ln, i) in DAMAGED else '')
            shown = 'P' if (ln, i) in SLIPS else L
            cells.append(f'<figure class="gc"><img src="img/glyphs/L{ln}_{i}.jpg" alt="line {ln} glyph {i}: {L}" loading="lazy">'
                         f'<figcaption class="{cls}">{shown}</figcaption></figure>')
        out.append('<div class="word">' + ''.join(cells) + '</div>')
    return '<div class="line"><span class="ln">' + str(ln) + '</span>' + ''.join(out) + '</div>'
strips = ''.join(strip(ln) for ln in range(1, 10))

SHAPE = {
 'A': 'Downward triangle under a bar, sometimes with a short stem: an upside-down A (∀).',
 'B': 'Stem standing on a baseline, with a closed loop on its right (like <span class="jp">上</span> with a loop).',
 'C': 'Small cross-like shape. Both instances are faint.',
 'D': 'A “&gt;” closed on the right with a middle bar (∋). Once drawn as a small box (DO).',
 'E': 'A stem hanging from a wavy top bar. It is written loosely: as a hooked T, an arch with a tail, or a heart shape.',
 'H': 'Tick, bar, then two legs (like <span class="jp">ス</span> / ㅊ).',
 'I': 'Top bar bending down at the right, a crossbar, then a stem (like <span class="jp">子</span>).',
 'K': 'Arch with a tail. It appears once and looks much like the arch form of E; LOOK settles it.',
 'L': 'Stem with a bowl at the lower right (b). In both WALLs the second L also has a crossbar.',
 'M': 'Wide arch over a double-barred stem.',
 'N': 'Stem with a crossbar and a small bowl at the foot (like <span class="jp">ち</span>).',
 'O': 'Stem with a loop at the top and a crossbar (ϕ).',
 'P': 'Both P’s of SUPPOSED are written with the T glyph; see Notes.',
 'R': 'Stem crossed by two bars (like <span class="jp">キ</span> / <span class="jp">土</span>).',
 'S': 'Stem on a baseline with an open cup or hook on the right, or a cup on a pedestal (⊔ on ⊥).',
 'T': 'Tall stem with a bar to the right and a bowl under the bar (like <span class="jp">せ</span> / θ).',
 'U': 'Small loop on a stem on a base, like a keyhole.',
 'W': 'Three bars closed on the right (like <span class="jp">ヨ</span>).',
 'Y': 'Bracket “[” with a small tick inside.',
}
by = collections.defaultdict(list)
for key, L in sorted(LETTER.items()):
    if key in DAMAGED: continue
    by['P' if key in SLIPS else L].append(key)
alpha_rows = ''
for L in sorted(by):
    imgs = ''.join(f'<img class="ex" src="img/glyphs/L{ln}_{i}.jpg" alt="{L}, line {ln}">' for ln, i in by[L])
    alpha_rows += f'<tr><td class="mono big">{L}</td><td class="n">{len(by[L])}</td><td><div class="exs">{imgs}</div></td><td>{SHAPE[L]}</td></tr>'
used = ''.join(sorted(by))
unused = ''.join(c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in by)
n_glyphs = len(LETTER) - len(DAMAGED)
plain_html = '<br>'.join(' '.join(PLAIN[ln]) for ln in range(1, 10)).replace('SUPPOSED', 'SU<span class="slip">PP</span>OSED')

PAGE = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wall graffiti in a homemade alphabet: “Mysteries are behind this wall”</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--accent-soft:#f6e3d9;
--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme: dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--accent-soft:#3a2a22;
--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018}}}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header{{padding:28px 24px 8px;max-width:1100px;margin:0 auto}}
h1{{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}} h1 .sub{{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}}
h2{{font-size:20px;margin:0 0 6px}} h3{{font-size:16px;margin:22px 0 6px}} p{{margin:6px 0 10px}} a{{color:var(--accent)}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin:10px 0 0}}
nav{{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}}
nav .in{{max-width:1100px;margin:0 auto;padding:8px 24px;display:flex;gap:16px;flex-wrap:wrap;font-size:13px}}
nav a{{color:var(--muted);text-decoration:none}} nav a:hover{{color:var(--accent)}}
main{{max-width:1100px;margin:0 auto;padding:0 24px 80px}} section{{margin-top:40px}}
.plain{{font:600 22px/1.55 var(--mono);letter-spacing:.06em;background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 20px;margin:12px 0}}
.slip{{color:var(--warn)}} .muted{{color:var(--muted)}} .small{{font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:13.5px;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden}}
th,td{{padding:6px 9px;text-align:left;border-bottom:1px solid var(--line);vertical-align:middle}}
th{{background:var(--soft);font-weight:600;font-size:12.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
tr:last-child td{{border-bottom:0}} td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums}} td.big{{font-size:20px;font-weight:700}}
code,.mono{{font-family:var(--mono)}} code{{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:12.5px}}
.panel{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:10px 0}}
.callout{{border-left:4px solid var(--accent);background:var(--accent-soft);border-radius:0 8px 8px 0;padding:10px 14px;margin:12px 0}}
figure.photo{{margin:10px 0}} figure.photo img{{max-width:100%;border-radius:8px;border:1px solid var(--line)}}
figure.photo figcaption{{font-size:13px;color:var(--muted)}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;align-items:start}}
@media (max-width:800px){{.twocol{{grid-template-columns:1fr}}}}
.line{{display:flex;flex-wrap:wrap;align-items:flex-end;gap:6px 22px;padding:8px 0;border-bottom:1px dashed var(--line)}}
.line .ln{{width:22px;font-weight:700;color:var(--muted);align-self:center}}
.word{{display:flex;gap:3px;background:var(--soft);padding:4px;border-radius:6px}}
figure.gc{{margin:0;text-align:center}} figure.gc img{{height:60px;display:block;border-radius:3px}}
figure.gc figcaption{{font:700 15px var(--mono);color:var(--good)}} figure.gc figcaption.slip{{color:var(--warn)}} figure.gc figcaption.dmg{{color:var(--muted)}}
.exs{{display:flex;flex-wrap:wrap;gap:3px}} img.ex{{height:46px;border-radius:3px;display:block}}
.jp{{font-family:"Hiragino Sans","Noto Sans CJK JP","Yu Gothic",sans-serif}}
ul.tight li{{margin:4px 0}}
</style>
</head>
<body>
<header>
<h1>Wall graffiti in a homemade alphabet<span class="sub">White paint-marker glyphs on a concrete wall, next to the word “Ψύπρα”. Posted to r/codes as
<a href="https://www.reddit.com/r/codes/comments/1y7uvsw/anyone_know_what_this_says/">“Anyone know what this says?”</a> by u/Intelligent-Job-8479</span></h1>
<div class="status">Solved: English in a one-glyph-per-letter homemade alphabet</div>
</header>
<nav><div class="in"><a href="#plaintext">Plaintext</a><a href="#source">Source</a><a href="#reading">Glyph by glyph</a><a href="#alphabet">Alphabet</a><a href="#notes">Notes</a><a href="#files">Files</a></div></nav>
<main>

<section id="plaintext">
<h2>Plaintext</h2>
<div class="plain">{plain_html}</div>
<p>The reading was posted in the Reddit thread. I checked it here glyph by glyph against the photo. All {n_glyphs} glyphs outside the plaster patch fit it.
The repeated words are written the same way each time, allowing for handwriting: WALL (lines 3 and 5), BEHIND (lines 2 and 4),
ITS (lines 6 and 7) and SECRET (lines 6 and 9). Each letter keeps one shape throughout. There are two exceptions, explained in
<a href="#notes">Notes</a>: the PP of SUPPOSED is written with the T glyph, and the plaster patch in line 7 hides the S and E of SUPPOSED.</p>
</section>

<section id="source">
<h2>Source</h2>
<div class="twocol">
<figure class="photo"><img src="img/annotated.jpg" alt="The wall photo with every glyph boxed and labelled with its letter"><figcaption>The inscription with every glyph
labelled with its letter. Orange boxes: the two P’s written as T, and the plaster patch over S E.</figcaption></figure>
<figure class="photo"><img src="img/solution_posted.jpg" alt="The solution as posted: letters written over the glyphs"><figcaption>The solution as posted in the thread.
The red TT marks the two glyphs that read as T but must be P.</figcaption></figure>
</div>
<p class="small muted">Photo as posted (downsized): <a href="img/photo.jpg">img/photo.jpg</a>. The Greek word <b>Ψύπρα</b> top right and the stick figure are
separate from the message. Ψύπρα is in a different pen (dark grey marker) and a different hand.</p>
</section>

<section id="reading">
<h2>Glyph by glyph</h2>
<p>Each glyph is cropped from the original photo, with its letter underneath. Word groups follow the gaps on the wall.</p>
<div class="panel">{strips}</div>
</section>

<section id="alphabet">
<h2>The alphabet</h2>
<p>The message uses {len(used)} letters ({used}). The other {len(unused)} ({unused}) don’t occur, so their glyphs are unknown. Several shapes resemble
Japanese kana or kanji, but the alphabet is a private one-glyph-per-letter substitution for English. Apart from A, which looks like an
upside-down A, the glyphs don’t follow an obvious rule.</p>
<table><tr><th>Letter</th><th class="n">Count</th><th>Every instance</th><th>Shape</th></tr>{alpha_rows}</table>
</section>

<section id="notes">
<h2>Notes</h2>
<ul class="tight">
<li><b>SU<span class="slip">TT</span>OSED.</b> In line 7 both P’s of SUPPOSED are drawn with the same glyph as T (stem, bar and bowl), so the wall
literally reads SUTTOSED. It is probably the writer’s slip.</li>
<li><b>Plaster patch.</b> A patch of re-plastered concrete in line 7 covers the S and E of SUPPOSED. Only traces remain.</li>
<li><b>E is written loosely.</b> All 11 E’s have a wavy top bar with a stem hanging from it, but the stem moves around. That gives forms that look
like a hooked T, an arch with a tail, or a heart. The single K (in LOOK) is close to the arch form.</li>
<li><b>S, B and R are close.</b> All three stand on a baseline. S has an open cup or hook on the right, B a closed loop, and R a crossbar through the stem. The R of SECRET in line 6 is faint and looks more like the S form, while line 9 writes the same word with a clear S and R.</li>
<li><b>Double L.</b> Both times WALL is written, the second L carries an extra crossbar that the first doesn’t.</li>
<li><b>Faint glyphs.</b> C appears twice, both faint (lines 6 and 9). Line 9 is the faintest line, but SECRET is certain from line 6.</li>
</ul>
</section>

<section id="files">
<h2>Files</h2>
<ul class="tight small">
<li><code>glyphs.py</code>: every glyph position (pixel box in the original 3024×4032 photo).</li>
<li><code>build_report.py</code>: this page and the annotated figure. The plaintext-to-glyph alignment is the <code>PLAIN</code>/<code>WORDS</code> table at the top.</li>
<li><code>img/</code>: photo, glyph crops, annotated figure and the posted solution image.</li>
</ul>
</section>
</main>
</body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf8').write(PAGE)
print('ok', n_glyphs, used, unused)
