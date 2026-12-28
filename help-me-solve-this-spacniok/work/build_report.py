"""Build index.html for the r/codes 1m2226p note (Polish in Phoenician letters).
Run: /opt/homebrew/bin/python3.11 -I work/build_report.py   (after prep_images.py and make_glyphs.py)"""
import os, sys, json, html
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'work'))
from transcription import LINES, KEY

meta = json.load(open(os.path.join(root, 'results/glyphs.json'), encoding='utf-8'))
thread = json.load(open(os.path.join(root, 'src/reddit/thread.json'), encoding='utf-8'))
esc = html.escape

# visualizer geometry: img/text_rotated.jpg = crop (780,560,3080,2160) of ccw_full scaled to 1600 px wide
CX0, CY0, CX1, CY1 = 780, 560, 3080, 2160
S = 1600 / (CX1 - CX0)
VW, VH = 1600, round((CY1 - CY0) * S)

REP = {'A': 'L3_03', 'AQ': 'L3_06', 'C': 'L5_08', 'D': 'L5_03', 'E': 'L1_07', 'G2': 'L5_01', 'G1': 'L2_09',
       'H': 'L5_09', 'I': 'L1_04', 'J': 'L2_04', 'K': 'L1_08', 'M': 'L2_01', 'N': 'L5_06', 'O': 'L2_10',
       'P': 'L3_02', 'R': 'L1_06', 'S': 'L1_03', 'T': 'L3_07', 'W': 'L1_01', 'Z': 'L5_04', 'dot': 'L2_02',
       '(': 'L3_01', ')': 'L5_10'}
PHOEN = {'A': '\U00010900', 'AQ': '\U00010900', 'D': '\U00010903', 'E': '\U00010904', 'G1': '\U00010902',
         'G2': '\U00010912', 'H': '\U00010907', 'I': '\U00010909', 'J': '\U0001090B', 'K': '\U0001090A',
         'M': '\U0001090C', 'N': '\U0001090D', 'O': '\U00010908', 'P': '\U00010910', 'R': '\U00010913',
         'S': '\U00010911', 'T': '\U00010915', 'W': '\U00010914', 'Z': '\U00010906'}
ORDER = ['A', 'AQ', 'C', 'D', 'E', 'G2', 'G1', 'H', 'I', 'K', 'M', 'N', 'O', 'P', 'R', 'S', 'T', 'W', 'Z', 'J', 'dot', '(', ')']
CERT_CLASS = {'sure': 'c-sure', 'sure from context': 'c-ctx', 'probable (only in line 2)': 'c-prob', 'unknown': 'c-unk'}

glyphs = []
for g in meta:
    x0, y0, x1, y1 = g['box']
    glyphs.append({'id': f"L{g['line']}_{g['pos']:02d}", 'line': g['line'], 'pos': g['pos'], 'cls': g['cls'],
                   'r': g['reading'], 'f': g['file'],
                   'b': [round((x0 - CX0) * S, 1), round((y0 - CY0) * S, 1), round((x1 - x0) * S, 1), round((y1 - y0) * S, 1)]})
by_cls = {}
for g in glyphs:
    by_cls.setdefault(g['cls'], []).append(g)
counts = {c: len(v) for c, v in by_cls.items()}

def crop(gid, h=40, title=''):
    return f'<img src="img/glyphs/{gid}.jpg" alt="{esc(title or gid)}" title="{esc(title or gid)}" style="height:{h}px">'

# ---------- transcription table ----------
line_text = []
for li, line in enumerate(LINES, 1):
    line_text.append(''.join(KEY[c][0] if c != 'dot' else '. ' for c, _ in line))
NOTES = {
 'L1_01': 'cursive, one stroke; W-shaped like shin 𐤔 (read W, not Polish SZ)',
 'L1_02': 'yod-like stem with a long bar and a small tick on top; same letter as L1#4',
 'L1_03': 'slanted stroke with a bowl hanging on the right; only occurrence; S from WISIOREK',
 'L1_05': 'circle with a slanting bar (θ-like)',
 'L2_02': 'heavy dot on the baseline: full stop after an initial',
 'L2_03': 'three bars, like L1#7 and L2#8 (he = E)',
 'L2_04': 'unidentified: a stem with a hook to the left at the foot, like a mirrored lamed 𐤋 (L, or Ł by analogy with the turned A for Ą?)',
 'L2_07': 'head drawn as an open curl, otherwise like L1#6 (resh = R)',
 'L2_09': 'like gimel 𐤂 ("1"-shape); read G for the ending -EGO, although line 5 writes G with a qof-like letter',
 'L3_01': 'opening parenthesis',
 'L3_03': 'aleph with a long tail below the line',
 'L3_06': 'aleph turned on its side (a V with a cross-stroke) = Ą, needed by PAMIĄTKA',
 'L3_09': 'faint aleph',
 'L4_01': 'line 4 sits centred between lines 3 and 5',
 'L5_01': 'circle on a stem with a cross-bar, like qof 𐤒; G by context (GODZINACH)',
 'L5_06': 'curved stroke with a tick at the top-left = nun 𐤍',
 'L5_08': 'smaller arc without the tick: C (CH is written C + H)',
 'L5_09': 'ḥet 𐤇 (H with two bars); its right stem merges with the red margin line',
 'L5_10': 'closing parenthesis',
}
trows = []
for li, line in enumerate(LINES, 1):
    for gi, (cls, _) in enumerate(line, 1):
        gid = f'L{li}_{gi:02d}'
        rd, src, cert = KEY[cls]
        trows.append(f'<tr class="{CERT_CLASS.get(cert, "")}"><td class="mono">{li}.{gi}</td><td class="ex">{crop(gid, 44)}</td>'
                     f'<td class="L">{esc(rd)}</td><td>{esc(src)}</td><td class="small">{esc(NOTES.get(gid, ""))}</td></tr>')

# ---------- key tables ----------
krows = []
for cls in ORDER:
    rd, src, cert = KEY[cls]
    ex = ' '.join(crop(g['id'], 40, f"{g['id']} = {g['r']}") for g in by_cls.get(cls, []))
    ph = PHOEN.get(cls, '')
    krows.append(f'<tr class="{CERT_CLASS.get(cert, "")}"><td class="L">{esc(rd)}</td><td class="ex">{ex}</td>'
                 f'<td class="ph">{ph}</td><td>{esc(src)}</td><td class="n">{counts.get(cls, 0)}</td><td class="small">{esc(cert)}</td></tr>')
POLISH = 'A Ą B C Ć D E Ę F G H I J K L Ł M N Ń O Ó P R S Ś T U W Y Z Ź Ż'.split()
L2C = {'A': ['A'], 'Ą': ['AQ'], 'C': ['C'], 'D': ['D'], 'E': ['E'], 'G': ['G2', 'G1'], 'H': ['H'], 'I': ['I'], 'K': ['K'],
       'M': ['M'], 'N': ['N'], 'O': ['O'], 'P': ['P'], 'R': ['R'], 'S': ['S'], 'T': ['T'], 'W': ['W'], 'Z': ['Z']}
UNATT = {'B': 'bet 𐤁 (expected)', 'F': 'waw 𐤅? (expected)', 'U': 'waw 𐤅? (expected)', 'Y': 'waw 𐤅 or yod? (expected)',
         'J': 'yod 𐤉 (the I letter)? or the unread hook of line 2', 'L': 'lamed 𐤋 (expected); maybe the unread hook of line 2',
         'Ł': 'maybe the unread hook of line 2 (a mirrored lamed)', 'Ć': '', 'Ę': '', 'Ń': '', 'Ó': '', 'Ś': '', 'Ź': '', 'Ż': ''}
lrows = []
for L in POLISH:
    if L in L2C:
        cells = ' '.join(f'{crop(REP[c], 40)} <span class="small muted">{esc(KEY[c][1].split(" (")[0])}</span>' for c in L2C[L])
        n = sum(counts.get(c, 0) for c in L2C[L])
        lrows.append(f'<tr><td class="L">{L}</td><td class="ex">{cells}</td><td class="n">{n}</td></tr>')
    else:
        lrows.append(f'<tr class="na"><td class="L">{L}</td><td class="small muted">not in the note{(" — " + esc(UNATT[L])) if UNATT.get(L) else ""}</td><td class="n">0</td></tr>')

# ---------- interlinear ----------
inter = []
for li, line in enumerate(LINES, 1):
    cells = []
    for gi, (cls, _) in enumerate(line, 1):
        gid = f'L{li}_{gi:02d}'
        rd = KEY[cls][0]
        cells.append(f'<figure class="gw" data-cls="{esc(cls)}" data-id="{gid}"><img src="img/glyphs/{gid}.jpg" alt="{esc(rd)}">'
                     f'<figcaption>{esc(rd)}</figcaption></figure>')
    inter.append(f'<div class="bline"><span class="ln">{li}</span>{"".join(cells)}</div>')

# ---------- thread ----------
crows = []
for c in thread['comments']:
    if c['author'] == 'AutoModerator':
        continue
    who = c['author']
    body = esc(c['body'] or '')
    rep = ' (reply to u/YefimShifrin)' if c.get('parentid') == 't1_n3ligys' else ''
    crows.append(f'<li><a href="https://www.reddit.com/user/{who}/">u/{who}</a>, {c["created"][:10]}{rep}: “{body}”</li>')

data = {'glyphs': glyphs, 'key': {c: {'r': KEY[c][0], 'src': KEY[c][1], 'cert': KEY[c][2], 'ph': PHOEN.get(c, '')} for c in KEY},
        'rep': REP, 'order': ORDER}

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>“Help me solve this!”: a Polish note written in the Phoenician alphabet (WISIOREK … PAMIĄTKA PO GODZINACH)</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#8a3b12;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1120px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}}
.sub{{color:var(--muted);font-size:14px}}
h2{{font-size:21px;margin:0 0 8px}} h3{{font-size:16px;margin:18px 0 6px}}
section{{margin-top:40px}}
a{{color:var(--blue)}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}}
code,.mono{{font-family:var(--mono);font-size:13px}}
code{{background:var(--soft);padding:1px 5px;border-radius:4px}}
.answer{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);border-radius:10px;overflow:hidden;border:1px solid var(--line);background:#fffef9}}
@media (max-width:760px){{.answer{{grid-template-columns:1fr}}}}
.answer>div{{padding:16px 22px;white-space:pre;font:600 21px/1.65 var(--mono)}}
.answer .en{{font:500 18px/1.85 -apple-system,Segoe UI,sans-serif;border-left:1px dashed #e5d9c3;color:#3b4250}}
.answer .hd{{display:block;font:600 11px/1.2 -apple-system,Segoe UI,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8a8f98;margin-bottom:6px;white-space:normal}}
.q{{color:#c62828}}
nav.toc{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin-top:22px}}
nav.toc ol{{margin:4px 0;padding-left:22px;columns:2;column-gap:30px}}
@media (max-width:700px){{nav.toc ol{{columns:1}}}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);gap:22px;align-items:start}}
@media (max-width:820px){{.twocol{{grid-template-columns:1fr}}}}
figure.ph{{margin:0}} figure.ph img{{width:100%;height:auto;border:1px solid var(--line);border-radius:8px}}
figure.ph figcaption{{font-size:13px;color:var(--muted)}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}}
table{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}}
th,td{{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
td.L{{font:700 19px var(--mono);color:var(--accent);width:48px;text-align:center}}
td.ph{{font:28px "Noto Sans Phoenician",sans-serif;width:56px;text-align:center}}
td.ex img{{height:40px;width:auto;margin:1px;border-radius:3px;vertical-align:middle}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums;width:50px}}
tr.na td{{opacity:.65}} tr.c-unk td.L{{color:#c62828}} tr.c-prob td.L{{color:var(--warn)}}
.bline{{display:flex;flex-wrap:wrap;gap:6px 6px;align-items:flex-end;padding:10px 0;border-bottom:1px solid var(--line)}}
.bline .ln{{width:22px;color:var(--muted);font-size:12px;align-self:center}}
figure.gw{{margin:0;cursor:pointer;border-radius:5px;padding:2px}}
figure.gw img{{display:block;height:58px;width:auto;border-radius:4px}}
figure.gw figcaption{{text-align:center;font:700 16px var(--mono);color:var(--accent)}}
figure.gw.hl{{background:#ffd54a88}} figure.gw.hl2{{background:#ff6b6b88}}
.hide-r figure.gw figcaption{{visibility:hidden}}
.viz{{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:20px;align-items:start}}
@media (max-width:860px){{.viz{{grid-template-columns:1fr}}}}
.photo{{position:relative;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#ddd}}
.photo img{{display:block;width:100%;height:auto}}
.photo svg{{position:absolute;inset:0;width:100%;height:100%}}
.photo rect{{fill:transparent;stroke:transparent;stroke-width:2;cursor:pointer}}
.photo.boxes rect{{stroke:#8a3b1266}}
.photo rect.hl{{fill:#ffd54a55;stroke:#c48a00}} .photo rect.hl2{{fill:#ff6b6b55;stroke:#c62828}}
.photo text{{font:700 30px var(--mono);fill:#8a3b12;paint-order:stroke;stroke:#fffef6;stroke-width:5px;pointer-events:none;text-anchor:middle}}
.photo.noletters text{{display:none}}
.controls{{display:flex;gap:16px;font-size:13px;color:var(--muted);margin-top:6px;flex-wrap:wrap}}
.reading{{position:sticky;top:10px}}
.rline{{font:18px/1.9 var(--mono);white-space:pre-wrap}}
.rline .lt{{cursor:pointer;border-radius:3px;padding:0 1px}}
.rline .lt.hl{{background:#ffd54a88}} .rline .lt.hl2{{background:#ff6b6b88}}
.detail{{margin-top:10px;border-top:1px solid var(--line);padding-top:10px;min-height:130px}}
.detail img{{height:64px;border-radius:4px;margin:2px}}
.detail .big{{font:700 26px var(--mono);color:var(--accent)}}
textarea{{width:100%;font:15px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}}
#enc-img{{background:#fffef9;border:1px solid var(--line);border-radius:8px;padding:10px;margin-top:8px;min-height:70px;display:flex;flex-wrap:wrap;align-items:flex-end;gap:2px 1px}}
#enc-img img{{height:46px;width:auto}}
#enc-img .sp{{width:20px}} #enc-img .br{{flex-basis:100%;height:6px}}
#enc-img .x{{height:46px;min-width:26px;display:inline-flex;align-items:center;justify-content:center;color:#999;border:1px dashed #bbb;border-radius:3px;font:600 16px var(--mono);padding:0 3px}}
#palette{{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0}}
#palette button{{padding:2px 3px;display:flex;flex-direction:column;align-items:center}}
#palette button img{{height:42px;width:auto}}
#palette button span{{font:600 12px var(--mono);color:var(--accent)}}
.out{{font:16px/1.6 var(--mono);background:var(--soft);border-radius:6px;padding:8px 10px;margin-top:6px;white-space:pre-wrap;word-break:break-word;min-height:2.2em}}
button{{font:inherit;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}}
ul.notes li{{margin:6px 0}}
pre.check{{font:12.5px/1.45 var(--mono);background:var(--soft);padding:10px 12px;border-radius:6px;overflow-x:auto;white-space:pre-wrap}}
footer{{max-width:1120px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}}
</style>
</head>
<body>
<header>
<h1>“Help me solve this!”: a Polish note written in the Phoenician alphabet</h1>
<div class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/1m2226p/help_me_solve_this/">1m2226p</a> by
<a href="https://www.reddit.com/user/Spacniok/">u/Spacniok</a>, 2025-07-17, found in a student’s book bought online. Report written 2026-12-25.</div>
<div class="status">Read: 4 of the 5 words are certain; one word in line 2 (probably a name) is not</div>
</header>
<main>

<section id="answer">
<h2>What it says</h2>
<div class="answer">
<div><span class="hd">Polish, as written (photo turned upright)</span>WISIOREK
M. E<span class="q">?</span>ODREGO
(PAMIĄTKA
      PO
 GODZINACH)</div>
<div class="en"><span class="hd">English</span>Pendant
of M. E<span class="q">?</span>odry <span class="small muted">(a name? one letter unread)</span>
(a keepsake
from
after hours)</div>
</div>
<p><b>Method in one line:</b> the student wrote Polish letter by letter, <b>left to right</b>, with letters copied from the
<b>Phoenician alphabet</b> (the table printed in Polish school history books), using the Latin letter each one turned into
(aleph = A, he = E, yod = I, kaf = K, mem = M, nun = N, pe = P, resh = R, dalet = D, zayin = Z, ḥet = H, taw = T),
picking look-alikes for the rest (the W-shaped shin for W) and making up a few (a turned A for Ą, a small arc for C).
The photo on Reddit is sideways: turn it 90° counter-clockwise.</p>
<p><b>Status:</b> WISIOREK (“pendant”), PAMIĄTKA (“keepsake”), PO and GODZINACH (“after hours”) are each the only Polish word
that fits their letters, and all of them use one consistent alphabet. Line 2 begins with an initial, “M.”, and ends in the Polish
genitive ending -EGO (“of …”), but its 4th letter is a hook that appears nowhere else, and no Polish word fits
<code>E?ODREGO</code> for any letter in that slot, so line 2 is probably a person’s name (whose pendant it was). The pencil drawing on the same page is probably
the pendant itself (a long diamond / teardrop shape).</p>
</section>

<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#note">The note (original photo)</a></li>
<li><a href="#viz">Visualizer: photo with reading</a></li>
<li><a href="#interlinear">Interlinear glyph view</a></li>
<li><a href="#transcription">Transcription, glyph by glyph</a></li>
<li><a href="#key">Full key table (both directions)</a></li>
<li><a href="#codec">Encoder / decoder</a></li>
<li><a href="#method">How it was found</a></li>
<li><a href="#deadends">Dead ends and ruled-out readings</a></li>
<li><a href="#line2">Line 2: what is and isn’t known</a></li>
<li><a href="#source">Source, thread and credits</a></li>
<li><a href="#open">Open questions</a></li>
<li><a href="#files">Files</a></li>
</ol>
</nav>

<section id="note">
<h2>1. The note</h2>
<div class="twocol">
<figure class="ph"><a href="src/reddit/iopgn3t0aedf1.jpg"><img src="img/note_original.jpg" alt="Original photo as posted: sideways squared notebook page with a pencil sketch at the top and five lines of symbols running downwards"></a>
<figcaption>As posted (<a href="https://i.redd.it/iopgn3t0aedf1.jpeg">i.redd.it/iopgn3t0aedf1.jpeg</a>, 3000×4000; click for the full-size copy).</figcaption></figure>
<figure class="ph"><img src="img/note_rotated.jpg" alt="The same photo turned 90 degrees counter-clockwise: pencil sketch on the left, five lines of Phoenician-like letters, red margin on the right">
<figcaption>Turned 90° counter-clockwise. Now the letters stand upright and match the Phoenician letter forms (compare <a href="#method">the chart below</a>);
the red margin is on the right. The lines run left to right; “PO” is squeezed in, centred, between lines 3 and 5.</figcaption></figure>
</div>
</section>

<section id="viz">
<h2>2. Visualizer: photo with reading</h2>
<p class="small muted">Hover a box on the photo or a letter in the reading: every glyph of the same kind lights up, and the panel shows its source letter and all its occurrences. Click to pin.</p>
<div class="viz">
<div>
<div class="photo boxes" id="photo"><img src="img/text_rotated.jpg" alt="Text area of the note, upright">
<svg viewBox="0 0 {VW} {VH}" id="svg"></svg></div>
<div class="controls"><label><input type="checkbox" id="cb-boxes" checked> boxes</label><label><input type="checkbox" id="cb-letters"> letters on photo</label></div>
</div>
<div class="reading">
<div id="rtext"></div>
<div class="detail" id="detail"><span class="muted small">Hover a glyph…</span></div>
</div>
</div>
</section>

<section id="interlinear">
<h2>3. Interlinear glyph view</h2>
<p class="small muted">Every glyph cut from the photo, with its reading. Hover to highlight the other glyphs of the same kind.
<label><input type="checkbox" id="cb-hide"> hide readings (try it yourself)</label></p>
<div id="inter">{''.join(inter)}</div>
</section>

<section id="transcription">
<h2>4. Transcription, glyph by glyph</h2>
<p>Transcribed by eye from the full-resolution photo (3000×4000), turned upright, zooming into each glyph; each glyph was then cut out
by an ink mask (<code>work/make_glyphs.py</code>). 36 letters + a full stop + two parentheses (39 glyphs). In plain text:</p>
<pre class="check">line 1   {line_text[0]}
line 2   {line_text[1].replace('?', '?')}        (? = the unread hook)
line 3   {line_text[2]}
line 4     {line_text[3]}           (written centred between lines 3 and 5)
line 5   {line_text[4]}

as Phoenician letters (closest form, left to right):
line 1   šin yod ṣade? yod ṭet/ʿayin resh he kaf
line 2   mem . he [hook] ṭet/ʿayin dalet resh he gimel ṭet/ʿayin
line 3   ( pe aleph mem yod aleph-turned taw kaf aleph
line 4   pe ṭet/ʿayin
line 5   qof ṭet/ʿayin dalet zayin yod nun [arc] ḥet )</pre>
<p class="note">Uncertain readings: <b>2.4</b> (the hook: unknown letter); <b>2.9</b> (a gimel “1”, read G for the ending -EGO even though line 5 writes G
with a qof-like letter); <b>1.3</b> and <b>5.8</b> occur only once and are fixed only by the words they are in (S, C). Everything else is either a clear
Phoenician letter or repeats in more than one word with the same value.</p>
<table>
<tr><th>#</th><th>glyph</th><th>reads</th><th>source letter</th><th>notes</th></tr>
{''.join(trows)}
</table>
</section>

<section id="key">
<h2>5. Full key table</h2>
<p class="small muted">The Phoenician column uses the Unicode Phoenician block; it shows only if your system has a font for it (macOS ships Noto Sans Phoenician).
The same comparison as a picture is in <a href="#method">How it was found</a>.</p>
<h3>Glyph → letter</h3>
<table>
<tr><th>reads</th><th>all occurrences in the note</th><th>Phoen.</th><th>source</th><th class="n">count</th><th>certainty</th></tr>
{''.join(krows)}
</table>
<h3>Letter → glyph (Polish alphabet)</h3>
<table>
<tr><th>letter</th><th>glyph(s) used</th><th class="n">count</th></tr>
{''.join(lrows)}
</table>
</section>

<section id="codec">
<h2>6. Encoder / decoder</h2>
<h3>Encoder: Polish → the student’s alphabet</h3>
<textarea id="enc-in" rows="3">WISIOREK
(PAMIĄTKA PO GODZINACH)</textarea>
<div id="enc-img"></div>
<p class="small muted">Uses one glyph cut from the note per letter (G = the qof-like form of line 5). Letters that never occur in the note (B, F, L, U, Y, Ł, Ó, Ę, Ś, Ż …) appear as dashed boxes.</p>
<h3>Decoder: click the glyphs</h3>
<div id="palette"></div>
<div><button id="dec-sp">space</button> <button id="dec-nl">new line</button> <button id="dec-bs">⌫</button> <button id="dec-clr">clear</button> <button id="dec-note">load the whole note</button></div>
<div class="out" id="dec-out"></div>
</section>

<section id="method">
<h2>7. How it was found</h2>
<ol>
<li><b>Orientation.</b> The photo is sideways. Turned one way the symbols look like upside-down letters; turned 90° counter-clockwise they
stand upright and every repeated symbol (a reversed three-bar E, a reversed K, a “9”, a triangle, an I-beam) matches a letter of the
<b>Phoenician alphabet</b> as drawn in modern charts (Noto Sans Phoenician below). The opening and closing parentheses work in both
orientations, so they don’t decide it; the letter shapes do.</li>
<li><b>First try, textbook values, right to left.</b> Phoenician is written right to left, and the lines here end flush against the red margin,
so I first read right to left with the standard values. Nonsense (line 1 = <i>K E R O I ? P M</i>, line 2 = <i>O G E R D O ? E . M</i>).
Left to right with strict textbook values (shin = SZ, ṣade = C, qof = Q, tet = T) was also nonsense.</li>
<li><b>Break-in: the short lines.</b> Read left to right, line 4 is <i>pe + circle</i> = <b>PO</b>, and line 5 is <i>? O D Z I N A ? H</i>
with dalet, zayin, yod, nun, aleph and ḥet in their usual Latin values. In the 3.27 million Polish word forms of the SJP list only
<b>godzinach</b> and <b>rodzinach</b> fit; R is already the “9” (resh) elsewhere, so <b>PO GODZINACH</b>, “after hours”. The qof-like first glyph is G here.</li>
<li><b>Line 3:</b> <i>P ? M I ? T K ?</i> with glyphs 2 and 9 the same aleph has exactly one Polish solution, <b>PAMIĄTKA</b> (“keepsake”), and the odd
V-with-a-bar glyph is Ą (an aleph turned on its side: the student built Ą from A).</li>
<li><b>Line 1:</b> <i>? I ? I O R E K</i> (the two-bar yod twice) fits <b>bisiorek</b>, <b>pisiorek</b>, <b>wisiorek</b>; P is already pe and the first glyph is the
W-shaped shin written in one cursive stroke, so <b>WISIOREK</b>, “pendant”. That makes the slanted stroke + bowl the S.</li>
<li><b>Line 2</b> gives M . E ? O D R E G O; see <a href="#line2">section 9</a>.</li>
</ol>
<figure class="ph" style="max-width:900px"><img src="img/phoenician_compare.png" alt="Each glyph from the note beside the Phoenician letter it was taken from">
<figcaption>Each glyph of the note (left) beside the Phoenician letter it copies (right, Noto Sans Phoenician). Most are close copies; W is a
cursive shin; G is a qof (the gimel “1” turns up once, in line 2); S, C and the line-2 hook have no clear model.</figcaption></figure>
<h3>Polish word-list searches (<code>work/word_search.py</code>, output <code>results/word_search.txt</code>)</h3>
<table>
<tr><th>line</th><th>pattern</th><th class="n">hits</th><th>words</th></tr>
<tr><td>5</td><td><code>??DZINA?H</code> (only dalet, zayin, yod, nun, aleph, ḥet fixed)</td><td class="n">9</td><td class="small">bździnach cedzinach gadzinach <b>godzinach</b> kidzinach ludzinach rędzinach rodzinach sędzinach</td></tr>
<tr><td>5</td><td><code>?ODZINA?H</code></td><td class="n">2</td><td class="small"><b>godzinach</b>, rodzinach (R is taken by resh)</td></tr>
<tr><td>3</td><td><code>P?MI?TK?</code>, letters 2 = 9</td><td class="n">1</td><td class="small"><b>pamiątka</b></td></tr>
<tr><td>1</td><td><code>?I?IOREK</code></td><td class="n">3</td><td class="small">bisiorek, pisiorek, <b>wisiorek</b></td></tr>
<tr><td>2</td><td><code>E?ODREGO</code>, <code>ME?ODREGO</code></td><td class="n">0</td><td class="small">—</td></tr>
<tr><td>2</td><td>any 1–4 letters + <code>ODREGO</code></td><td class="n">3</td><td class="small">modrego, niemodrego, szczodrego (none fits the glyph count)</td></tr>
</table>
<p class="small muted">Word list: SJP “słownik do gier” (sjp-20261204, 3,266,731 inflected forms), <a href="https://sjp.pl/sl/growy/">sjp.pl/sl/growy</a>; not stored in this folder.</p>
</section>

<section id="deadends">
<h2>8. Dead ends and ruled-out readings</h2>
<ul class="notes">
<li><b>Tolkien runes / Thror’s map</b> (u/Fun_Gas_340’s suggestion) and <b>runes in general</b> (u/BHHB336): the Hobbit map uses Anglo-Saxon futhorc runes,
which have no triangle, circle-with-bar, I-beam, “9” or three-bar E shapes; the glyphs match Phoenician letter for letter instead.</li>
<li><b>Reading right to left</b> (as Phoenician is written): nonsense for every line; the words only appear left to right.</li>
<li><b>Old Italic / Etruscan or archaic Greek values</b> (the same mirrored shapes: Ǝ, ꓘ, digamma, Θ): line 1 = K E R Θ V ? P M, nonsense either way.</li>
<li><b>Strict textbook transliteration</b> (shin = SZ, ṣade = C, qof = Q, ṭet = T, ʿayin = O): line 1 = SZ I C I T R E K, line 5 = Q O D Z I N A ? H; close,
which is the clue that the student used the alphabet loosely: letters by their Latin “descendant” and look-alikes.</li>
<li><b>Cipher on top of the alphabet:</b> not needed; once the letters are known the text is plain Polish.</li>
</ul>
</section>

<section id="line2">
<h2>9. Line 2: what is and isn’t known</h2>
<p>Line 2 is <code>M . E ? O D R E G O</code>: mem, a heavy full stop, he, an unknown hook, then O D R E G O with the same letters as the rest of the note
(the last O, E, R and D are certain; the “1” before the last O is gimel, the ancestor of G, so -EGO is the usual Polish genitive ending).
So it reads like “[the pendant] of M. E?odry”, an initial plus a surname or nickname in the genitive.</p>
<ul class="notes">
<li>No Polish word in the 3.27 M-form SJP list fits <code>E?ODREGO</code> or <code>ME?ODREGO</code> with any letter (or none) in the gap, and relaxing any one of D, R, G or O doesn’t help either.</li>
<li>By shape the hook is a mirrored lamed (L). Since the student made Ą by turning A on its side, a mirrored L could mean <b>Ł</b>; that gives
“M. EŁODREGO” or “M. ELODREGO”, still not a known word or name.</li>
<li>Reading the 3-bar glyph as yod (J) or samekh (S) instead of he doesn’t produce a word either (“szczodrego”, generous, would need SZ and CZ
written as single glyphs, but the student writes CH and DZ as two letters elsewhere).</li>
<li>Web searches for the candidate spellings (Ejodrego, Elodrego, Ełodrego, Jodrego) found nothing.</li>
</ul>
</section>

<section id="source">
<h2>10. Source, thread and credits</h2>
<ul class="notes">
<li>Post: <a href="https://www.reddit.com/r/codes/comments/1m2226p/help_me_solve_this/">“Help me solve this!”</a>, r/codes, 2025-07-17 08:25 UTC, by
<a href="https://www.reddit.com/user/Spacniok/">u/Spacniok</a>: “{esc(thread['post']['body'])}” Image: <a href="https://i.redd.it/iopgn3t0aedf1.jpeg">https://i.redd.it/iopgn3t0aedf1.jpeg</a>. Flair: Unsolved.</li>
<li>Comments (the saved page shows 5 of the 6 counted; the missing one was probably deleted or collapsed, and the Arctic Shift and Wayback archives were unreachable on 2026-12-25):
<ul>{''.join(crows)}</ul></li>
<li>Nobody in the thread read the note; the key fact, that the language is probably Polish, came from OP’s reply to u/YefimShifrin.</li>
<li>Decipherment, transcription and this report: done for this collection, 2026-12-25.</li>
<li>Tools and references: Polish word list <a href="https://sjp.pl/sl/growy/">SJP “słownik do gier”</a>; Phoenician letter forms from
Google’s Noto Sans Phoenician (system font); <a href="https://pl.wikipedia.org/wiki/Alfabet_fenicki">Polish Wikipedia, “Alfabet fenicki”</a> (letter names and their Latin descendants).</li>
</ul>
</section>

<section id="open">
<h2>11. Open questions</h2>
<ul class="notes">
<li>Line 2: who is “M. E?odry”? A better photo of the hook, or the book’s owner name, would settle it.</li>
<li>Why G is written two ways (qof in line 5, gimel in line 2), assuming the gimel reading in line 2 is right.</li>
<li>“PO GODZINACH” could also be “po Godzinach”, “from the Godzina family” (Godzina is a Polish surname); “pamiątka po …” often means a keepsake left by a person.
“After hours” is the plainer reading.</li>
<li>Which textbook table the student copied (the yod drawn as two bars on a stem and the circle-with-bar for O are not the usual chart forms).</li>
</ul>
</section>

<section id="files">
<h2>12. Files</h2>
<ul class="notes small">
<li><code>src/reddit/iopgn3t0aedf1.jpg</code>: the photo at full size; <code>src/reddit/thread.json</code>: post text and comments extracted from the saved Reddit page.</li>
<li><code>img/ccw_full.jpg</code> (photo turned upright, working coordinates), <code>img/glyphs/</code> (39 glyph crops), <code>img/phoenician_compare.png</code>.</li>
<li><code>work/prep_images.py</code>, <code>work/transcription.py</code> (glyph boxes + key), <code>work/make_glyphs.py</code>, <code>work/compare_fig.py</code>,
<code>work/word_search.py</code>, <code>work/extract_thread.py</code>, <code>work/build_report.py</code> (this page).</li>
<li><code>results/glyphs.json</code> (every glyph: line, position, class, reading, box), <code>results/word_search.txt</code>, <code>results/reading.txt</code>.</li>
</ul>
</section>
</main>
<footer>Report for the misc-crypto-mysteries collection, 2026-12-25.</footer>

<script>
const DATA = {json.dumps(data, ensure_ascii=False)};
const G = DATA.glyphs, K = DATA.key;
const svg = document.getElementById('svg'), NS = 'http://www.w3.org/2000/svg';
let pinned = null;
function els(cls){{ return document.querySelectorAll('[data-cls="'+CSS.escape(cls)+'"]'); }}
function clear(){{ document.querySelectorAll('.hl,.hl2').forEach(e=>e.classList.remove('hl','hl2')); }}
function show(id){{
  clear(); if(!id) return;
  const g = G.find(x=>x.id===id); if(!g) return;
  els(g.cls).forEach(e=>e.classList.add('hl'));
  document.querySelectorAll('[data-id="'+id+'"]').forEach(e=>{{e.classList.remove('hl');e.classList.add('hl2');}});
  const k = K[g.cls], occ = G.filter(x=>x.cls===g.cls);
  document.getElementById('detail').innerHTML =
    '<div><span class="big">'+(k.r==='?'?'?':k.r)+'</span> &nbsp;<span class="small muted">line '+g.line+', glyph '+g.pos+'</span></div>'+
    '<div class="small">'+k.src+' — <i>'+k.cert+'</i> '+(k.ph?'<span style="font-size:22px">'+k.ph+'</span>':'')+'</div>'+
    '<div>'+occ.map(o=>'<img src="'+o.f+'" title="'+o.id+'">').join('')+'</div>'+
    '<div class="small muted">'+occ.length+' occurrence'+(occ.length>1?'s':'')+'</div>';
}}
function bind(el,id){{
  el.addEventListener('mouseenter',()=>{{ if(!pinned) show(id); }});
  el.addEventListener('mouseleave',()=>{{ if(!pinned) {{ clear(); }} }});
  el.addEventListener('click',()=>{{ pinned = (pinned===id)?null:id; show(pinned||id); }});
}}
G.forEach(g=>{{
  const r = document.createElementNS(NS,'rect');
  r.setAttribute('x',g.b[0]); r.setAttribute('y',g.b[1]); r.setAttribute('width',g.b[2]); r.setAttribute('height',g.b[3]); r.setAttribute('rx',6);
  r.dataset.cls=g.cls; r.dataset.id=g.id; svg.appendChild(r); bind(r,g.id);
  const t = document.createElementNS(NS,'text'); t.setAttribute('x',g.b[0]+g.b[2]/2); t.setAttribute('y',g.b[1]+g.b[3]+28);
  t.textContent = g.r; svg.appendChild(t);
}});
const rt = document.getElementById('rtext');
const EN = {{1:'pendant',2:'of M. E?odry (name?)',3:'(keepsake',4:'from / after',5:'hours)'}};
for(let li=1; li<=5; li++){{
  const d = document.createElement('div'); d.className='rline';
  G.filter(g=>g.line===li).forEach(g=>{{ const s=document.createElement('span'); s.className='lt'; s.textContent=g.r; s.dataset.cls=g.cls; s.dataset.id=g.id; bind(s,g.id); d.appendChild(s); }});
  const e = document.createElement('span'); e.className='small muted'; e.textContent='   '+EN[li]; d.appendChild(e);
  rt.appendChild(d);
}}
document.querySelectorAll('#inter figure.gw').forEach(f=>bind(f,f.dataset.id));
document.getElementById('cb-boxes').onchange=e=>document.getElementById('photo').classList.toggle('boxes',e.target.checked);
const cbl=document.getElementById('cb-letters'); document.getElementById('photo').classList.add('noletters');
cbl.onchange=e=>document.getElementById('photo').classList.toggle('noletters',!e.target.checked);
document.getElementById('cb-hide').onchange=e=>document.getElementById('inter').classList.toggle('hide-r',e.target.checked);
// encoder
const L2C = {{'A':'A','Ą':'AQ','C':'C','D':'D','E':'E','G':'G2','H':'H','I':'I','K':'K','M':'M','N':'N','O':'O','P':'P','R':'R','S':'S','T':'T','W':'W','Z':'Z','.':'dot','(':'(',')':')'}};
function enc(){{
  const out=document.getElementById('enc-img'); out.innerHTML='';
  for(const ch of document.getElementById('enc-in').value.toUpperCase()){{
    if(ch==='\\n'){{ const b=document.createElement('div'); b.className='br'; out.appendChild(b); continue; }}
    if(ch===' '){{ const s=document.createElement('span'); s.className='sp'; out.appendChild(s); continue; }}
    const c=L2C[ch];
    if(c){{ const i=document.createElement('img'); i.src='img/glyphs/'+DATA.rep[c]+'.jpg'; i.alt=ch; i.title=ch+' = '+K[c].src; out.appendChild(i); }}
    else {{ const x=document.createElement('span'); x.className='x'; x.textContent=ch; x.title='not attested in the note'; out.appendChild(x); }}
  }}
}}
document.getElementById('enc-in').addEventListener('input',enc); enc();
// decoder
let dec='';
const pal=document.getElementById('palette'), dout=document.getElementById('dec-out');
function upd(){{ dout.textContent = dec || ' '; }}
DATA.order.forEach(c=>{{
  const b=document.createElement('button'); b.innerHTML='<img src="img/glyphs/'+DATA.rep[c]+'.jpg" alt=""><span>'+(K[c].r)+'</span>';
  b.title=K[c].src; b.onclick=()=>{{ dec += K[c].r; upd(); }}; pal.appendChild(b);
}});
document.getElementById('dec-sp').onclick=()=>{{dec+=' ';upd();}};
document.getElementById('dec-nl').onclick=()=>{{dec+='\\n';upd();}};
document.getElementById('dec-bs').onclick=()=>{{dec=[...dec].slice(0,-1).join('');upd();}};
document.getElementById('dec-clr').onclick=()=>{{dec='';upd();}};
document.getElementById('dec-note').onclick=()=>{{
  dec=[1,2,3,4,5].map(li=>G.filter(g=>g.line===li).map(g=>K[g.cls].r).join('')).join('\\n'); upd();
}};
upd();
</script>
</body>
</html>
'''
open(os.path.join(root, 'index.html'), 'w', encoding='utf-8').write(page)
open(os.path.join(root, 'results/reading.txt'), 'w', encoding='utf-8').write(
    'Polish (left to right, photo turned 90 deg counter-clockwise):\n' + '\n'.join(line_text) +
    '\n\nEnglish: Pendant / of M. E?odry (name? one letter unread) / (a keepsake / from / after hours)\n')
print('index.html written', len(page))
