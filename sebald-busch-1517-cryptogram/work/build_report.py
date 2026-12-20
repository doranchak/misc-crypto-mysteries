"""Build index.html (+ img/) for the Sebald Busch cryptogram report.
python3.11 -I work/build_report.py
Needs results/glyphs.json (work/glyphs.py) and src/00000807.jpg."""
import json, os, sys, html, statistics
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyphs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'img'); os.makedirs(IMG, exist_ok=True)
D = json.load(open(os.path.join(ROOT, 'results', 'glyphs.json')))
GL = D['glyphs']
KEY = D['key']
page = Image.open(os.path.join(ROOT, 'src', '00000807.jpg')).convert('RGB')

# ---------------------------------------------------------------- texts
WORDS_PLAIN = 'HILF MUTER GOTS UON HIMMEL UOR LAID UND SCANDEN ICH FAR DO HIN GEN NIRNBERG ACTUM AN TAG SANT SEBASTIANS TAG'.split()
WORDS_MODERN = ['hilf', 'Mutter', 'Gottes', 'vom', 'Himmel', 'vor', 'Leid', 'und', 'Schanden', 'ich', 'fahre', 'da', 'hin',
                'nach', 'Nürnberg', 'geschehen', 'am', 'Tag', 'Sankt', 'Sebastians', 'Tag']
SLIPS = {18: 'M', 19: 'M', 53: 'N'}          # 0-based symbol index -> intended letter

# ---------------------------------------------------------------- crops
X0, Y0, X1, Y1 = 330, 560, 2470, 960
crop = page.crop((X0, Y0, X1, Y1))
crop.save(os.path.join(IMG, 'crop.jpg'), quality=86)
CW, CH = crop.size
page.resize((page.width // 6, page.height // 6)).save(os.path.join(IMG, 'page_small.jpg'), quality=82)

SMALL = set('ABEFHD')          # labels of x-height-only signs: i, dot, v, o, e-stroke, e-shape
def line_center(g):
    xs = [(h['box'][1] + h['box'][3]) / 2 for h in GL
          if h['line'] == g['line'] and h['label'] in SMALL and abs((h['box'][0] + h['box'][2]) / 2 - (g['box'][0] + g['box'][2]) / 2) < 260]
    return statistics.median(xs)

for g in GL:
    g['lc'] = line_center(g)

SAMPLE = {'B': 62, 'R': 78, '6': 58, 'S': 41, 'I': 29, 'H': 38, 'L': 4, 'J': 88, 'G': 48, 'A': 49, 'O': 22,
          'P': 66, 'K': 68, 'F': 47, 'D': 9, 'Q': 72, 'C': 86, 'E': 14}   # 1-based symbol numbers
gimg = {}
for lab, num in SAMPLE.items():
    g = GL[num - 1]
    x0, y0, x1, y1 = g['box']; lc = g['lc']
    top = min(y0 - 6, lc - 62); bot = max(y1 + 6, lc + 70)
    cx = (x0 + x1) / 2; half = max((x1 - x0) / 2 + 8, 40)
    c = page.crop((int(cx - half), int(top), int(cx + half), int(bot)))
    h = 64; w = max(8, round(c.width * h / c.height))
    c = c.resize((w, h), Image.LANCZOS)
    fn = f'g_{"six" if lab == "6" else lab}.jpg'
    c.save(os.path.join(IMG, fn), quality=88)
    gimg[lab] = dict(src='img/' + fn, w=w, h=h)

words = []
for wi in sorted({g['word'] for g in GL}):
    ws = [i for i, g in enumerate(GL) if g['word'] == wi]
    bx = [GL[i]['box'] for i in ws]
    lc = statistics.median(GL[i]['lc'] for i in ws)
    x0 = min(b[0] for b in bx) - 10; x1 = max(b[2] for b in bx) + 10
    y0 = min(min(b[1] for b in bx) - 6, lc - 62); y1 = max(max(b[3] for b in bx) + 6, lc + 70)
    c = page.crop((x0, int(y0), x1, int(y1)))
    h = 70; w = round(c.width * h / c.height)
    c = c.resize((w, h), Image.LANCZOS)
    fn = f'w{wi:02d}.jpg'; c.save(os.path.join(IMG, fn), quality=86)
    words.append(dict(idx=ws, line=GL[ws[0]]['line'], src='img/' + fn, w=w, h=h))

# ---------------------------------------------------------------- helpers
E = html.escape
plain_of = {k: v['plain'] for k, v in KEY.items()}
asis = [plain_of[g['label']] for g in GL]
labels = [g['label'] for g in GL]
GERRY = 'GAOL PECHD JFCQ EFK GAKKHO EFD OBAI EKI QSBKIHK ASG LBD IF GAK JHKEADKOHDJ BSCEP BK CBJ QBKC QHRBQCABKQ CBJ'
KISCH = ('GAAD AECHD JFCC EFA GAKKHA EFD ABAIEAI NHBKIHK ABG LFD IF GAA '
         'LHAEADAOHDJBHCEA BA MBJ CBAC CHPBCCABAC MBJ')
ger_flat = GERRY.replace(' ', ''); kis_flat = KISCH.replace(' ', '')
assert len(ger_flat) == len(kis_flat) == len(GL) == 88
counts = {}
for l in labels: counts[l] = counts.get(l, 0) + 1
kis_of = {}
for l, k in zip(labels, kis_flat): kis_of.setdefault(l, set()).add(k)

SIGN = {'B': '•', 'R': 'ꝥ', '6': '6', 'S': 'i', 'I': '∴', 'H': 'ı', 'L': 'ꞇ', 'J': 'τ', 'G': '2', 'A': 'ʌ', 'O': 'λ',
        'P': 'ʌ‹', 'K': 'ʌ›', 'F': 'o', 'D': 'e', 'Q': '9~', 'C': '9|', 'E': 'v'}

def word_html(w):
    lab = ' '.join(labels[i] for i in w['idx'])
    asw = ''.join(asis[i] for i in w['idx'])
    wi = words.index(w)
    intended = WORDS_PLAIN[wi]
    extra = '' if asw == intended else f'<span class="sic">written {E(asw)}</span>'
    return (f'<figure class="word"><img src="{w["src"]}" width="{w["w"]}" height="{w["h"]}" alt="cipher word {wi+1}">'
            f'<figcaption><span class="gl">{E(lab)}</span><b>{E(intended)}</b>{extra}'
            f'<span class="mod">{E(WORDS_MODERN[wi])}</span></figcaption></figure>')

lines_html = ''
for ln in (1, 2, 3):
    ws = [w for w in words if w['line'] == ln]
    tail = ('<figure class="word"><img src="img/date.jpg" alt="ao 1517 in clear" height="70"><figcaption>'
            '<span class="gl">(clear)</span><b>ao 1517</b><span class="mod">anno 1517</span></figcaption></figure>') if ln == 3 else ''
    lines_html += f'<div class="bline"><span class="ln">{ln}</span>' + ''.join(word_html(w) for w in ws) + tail + '</div>\n'
db = D['date_box']
dc = page.crop((db[0] - 10, db[1] - 40, db[2] + 10, db[3] + 10)); dc = dc.resize((round(dc.width * 70 / dc.height), 70))
dc.save(os.path.join(IMG, 'date.jpg'), quality=86)

# key table rows (by plaintext letter)
order = sorted(KEY.items(), key=lambda kv: (kv[1]['plain'], kv[0] != 'R'))
key_rows = ''
for lab, info in order:
    gi = gimg[lab]
    ks = '/'.join(sorted(kis_of[lab]))
    note = ''
    if lab == '6': note = ' <span class="tag warn">Gerry: O</span>'
    if lab == 'K': note = ' <span class="tag warn">also written twice for M</span>'
    if lab == 'E': note = ' <span class="tag warn">also written once for N</span>'
    key_rows += (f'<tr><td class="L">{info["plain"]}</td><td class="gimg"><img src="{gi["src"]}" width="{gi["w"]}" height="{gi["h"]}" alt="sign for {info["plain"]}"></td>'
                 f'<td class="gn">{E(lab)}</td><td class="gn small">{E(ks)}</td><td>{E(info["desc"])}{note}</td><td class="n">{counts[lab]}</td></tr>\n')

# letter -> signs, sign -> letter compact tables
by_letter = {}
for lab, info in KEY.items(): by_letter.setdefault(info['plain'], []).append(lab)
l2s = ''.join(f'<tr><td class="L">{p}</td><td>' + ', '.join(f'<code>{E(l)}</code> {E(KEY[l]["desc"])}' for l in sorted(by_letter[p], key=lambda x: x != 'R')) + '</td></tr>'
              for p in sorted(by_letter))
absent = ', '.join(c for c in 'JKPQVWXYZ')
s2l = ''.join(f'<tr><td class="gn">{E(l)}</td><td>{E(KEY[l]["desc"])}</td><td class="L">{KEY[l]["plain"]}</td><td class="n">{counts[l]}</td></tr>'
              for l in sorted(KEY, key=lambda x: (x == '6', x)))

# visualizer boxes
vis_boxes = []
for i, g in enumerate(GL):
    x0, y0, x1, y1 = g['box']
    vis_boxes.append(dict(n=i + 1, l=g['label'], p=asis[i], q=SLIPS.get(i, asis[i]), w=g['word'],
                          x=round((x0 - X0) / CW * 100, 3), y=round((y0 - Y0) / CH * 100, 3),
                          bw=round((x1 - x0) / CW * 100, 3), bh=round((y1 - y0) / CH * 100, 3),
                          lx=round(((x0 + x1) / 2 - X0) / CW * 100, 3), ly=round((g['lc'] + 22 - Y0) / CH * 100, 3)))
keyjs = {k: dict(p=v['plain'], d=v['desc']) for k, v in KEY.items()}
gimgjs = {k: v for k, v in gimg.items()}
enc_letter = {}
for lab, info in KEY.items():
    if lab == '6': continue
    enc_letter[info['plain']] = lab

comparison = open(os.path.join(ROOT, 'results', 'transcription_comparison.txt'), encoding='utf-8').read()
blind = open(os.path.join(ROOT, 'results', 'blind_solve_de.txt'), encoding='utf-8').read()
rep_path = os.path.join(ROOT, 'results', 'blind_solve_de_repaired.txt')
blind_rep = open(rep_path, encoding='utf-8').read() if os.path.exists(rep_path) else '(not run)'

def jd_julian(y, m, d):
    a = (14 - m) // 12; y2 = y + 4800 - a; m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - 32083
weekday = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][jd_julian(1517, 1, 20) % 7]

BLOG = 'https://klausschmeh.net/who-can-decipher-the-sebald-busch-cryptogram-from-1517/'
def cm(n): return f'{BLOG}#comment-{n}'
WLB_VIEW = ('https://digital.wlb-stuttgart.de/sammlungen/sammlungsliste/werksansicht?tx_dlf%5Bdouble%5D=0&amp;tx_dlf%5Bid%5D=8634'
            '&amp;tx_dlf%5Border%5D=title&amp;tx_dlf%5Bpage%5D=807&amp;cHash=3c2624567e7e062f2f5d346faef119dc')
WLB_MAX = 'https://digital.wlb-stuttgart.de/content/urn:nbn:de:bsz:24-digibib-kxp16859429628/jpg/max/00000807.jpg'

HTML = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Sebald Busch cryptogram (1517): solved</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#7a4b1e;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--hi:#d9480f;
  --parch:#efe6d2;--ink2:#3b2a17;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#e0b07a;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--hi:#ff8a4c;
  --parch:#2a251c;--ink2:#f0e2c8}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1120px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}}
.sub{{color:var(--muted);font-size:14px}}
h2{{font-size:21px;margin:0 0 8px}} h3{{font-size:16px;margin:18px 0 6px}}
section{{margin-top:40px}}
a{{color:var(--blue)}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
pre{{font-family:var(--mono);font-size:12.5px;background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:10px 12px;overflow-x:auto;white-space:pre}}
.answer{{background:var(--parch);color:var(--ink2);border-radius:10px;padding:20px 26px;border:1px solid var(--line)}}
.answer .enhg{{font:600 22px/1.5 Georgia,"Times New Roman",serif;letter-spacing:.02em}}
.answer .tr{{margin-top:12px;font-size:15.5px}}
.answer .tr b{{display:block;color:var(--muted);font-weight:600;font-size:13px;text-transform:uppercase;letter-spacing:.04em}}
.toc{{columns:2;column-gap:30px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 20px 12px 34px;margin-top:18px}}
.toc li{{margin:3px 0;break-inside:avoid}}
@media (max-width:700px){{.toc{{columns:1}}}}
figure{{margin:0}}
.photo img{{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}}
.photo figcaption{{font-size:13px;color:var(--muted);margin-top:6px}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:22px;align-items:start}}
@media (max-width:820px){{.twocol{{grid-template-columns:1fr}}}}
.bline{{display:flex;flex-wrap:wrap;gap:12px 16px;align-items:flex-end;padding:12px 0;border-bottom:1px solid var(--line)}}
.bline .ln{{width:22px;color:var(--muted);font-size:12px;align-self:center}}
.word img{{display:block;max-width:100%;height:auto;border-radius:5px}}
.word figcaption{{display:flex;flex-direction:column;align-items:center;margin-top:4px;line-height:1.3}}
.word .gl{{font-family:var(--mono);font-size:12px;color:var(--muted)}}
.word b{{font-size:16px;letter-spacing:.1em;color:var(--accent)}}
.word .sic{{font-size:11.5px;color:var(--hi)}}
.word .mod{{font-size:12px;color:var(--muted);font-style:italic}}
table{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}}
th,td{{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
tr:last-child td{{border-bottom:0}}
td.L{{font:700 20px var(--mono);color:var(--accent);width:44px;text-align:center}}
td.gimg{{width:90px}} td.gimg img{{display:block;border-radius:4px;background:#e9dfcc}}
td.gn{{font-family:var(--mono);font-size:16px;width:70px}} td.gn.small{{font-size:13px}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums;width:60px}}
.tag{{display:inline-block;font-size:11.5px;border-radius:4px;padding:0 6px;margin-left:4px}}
.tag.warn{{background:var(--warn-soft);color:var(--warn);border:1px solid var(--warn)}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:18px}} @media (max-width:820px){{.grid2{{grid-template-columns:1fr}}}}
ol.steps li{{margin:8px 0}}
ul.notes li{{margin:6px 0}}
/* visualizer */
#vis{{position:relative;width:100%;border-radius:8px;overflow:hidden;border:1px solid var(--line);user-select:none}}
#vis img{{display:block;width:100%;height:auto}}
#vis .bx{{position:absolute;border:1.5px solid rgba(42,111,151,.0);border-radius:3px;cursor:pointer}}
#vis.showbox .bx{{border-color:rgba(42,111,151,.55)}}
#vis .lb{{position:absolute;transform:translate(-50%,0);font:700 clamp(9px,1.3vw,16px) var(--mono);color:#0b4f7a;
  text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 2px #fff;display:none;pointer-events:none}}
#vis.showplain .lb{{display:block}}
#vis .lb.slip{{color:#c2410c}}
#vis .bx.same{{background:rgba(255,200,0,.28);border-color:#d97706}}
#vis .bx.cur{{background:rgba(217,72,15,.30);border-color:var(--hi)}}
#visinfo{{min-height:44px;margin-top:8px;font-size:14px}}
.ctrl{{display:flex;flex-wrap:wrap;gap:16px;margin:8px 0;font-size:14px}}
#strip{{margin-top:10px;font:600 18px/1.9 var(--mono);letter-spacing:.06em}}
#strip .lt{{cursor:pointer;padding:1px 1px;border-radius:3px}}
#strip .lt.slip{{color:#c2410c;text-decoration:underline dotted}}
#strip .lt.cur{{background:rgba(217,72,15,.3)}} #strip .lt.same{{background:rgba(255,200,0,.3)}}
/* encoder */
textarea,input.t{{width:100%;font:15px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}}
#enc-out{{background:#e9dfcc;border-radius:10px;padding:12px;margin-top:10px;min-height:70px;display:flex;flex-wrap:wrap;align-items:flex-end;gap:2px 0}}
#enc-out img{{height:52px;width:auto}}
#enc-out .sp{{width:22px}} #enc-out .br{{flex-basis:100%;height:4px}}
#enc-out .x{{height:52px;min-width:24px;display:inline-flex;align-items:center;justify-content:center;color:#7a4b1e;border:1px dashed #7a4b1e88;border-radius:3px;font:600 16px var(--mono);padding:0 4px}}
.out{{font:15px/1.6 var(--mono);background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:8px 10px;min-height:38px;white-space:pre-wrap;word-break:break-word}}
footer{{max-width:1120px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}}
</style>
</head>
<body>
<header>
<h1>The Sebald Busch cryptogram (1517): solved</h1>
<div class="sub">Three enciphered lines on the inside back cover of a copy of Stöffler &amp; Pflaum's <i>Almanach nova</i> (Venice 1506), WLB Stuttgart <b>R 16 Stoe 1</b>.
Presented by Klaus Schmeh on 18 Dec 2026 in <a href="{BLOG}">“Who can decipher the Sebald Busch cryptogram from 1517?”</a> (find brought to him by Ulrich Kischko).
<b>Solved in the blog comments on 19 Dec 2026 by “Gerry”</b>, with a near-complete independent reading by “YefimShifrin”. This page re-checks that solution symbol by symbol against the scan.</div>
<div class="status">Solved: one sign per letter (simple substitution), Early New High German; solution by Gerry, confirmed here</div>
</header>
<main>

<section id="answer">
<h2>What it says</h2>
<div class="answer">
<div class="enhg">Hilf muter Gots uon Himmel uor laid und scanden.<br>Ich far do hin gen Nirnberg.<br>Actum an tag sant Sebastians tag. &nbsp;ao 1517</div>
<div class="tr"><b>Modern German</b> Hilf, Mutter Gottes vom Himmel, vor Leid und Schande! Ich fahre dahin, nach Nürnberg. Geschehen am Tag des heiligen Sebastian, anno 1517.</div>
<div class="tr"><b>English</b> Help, Mother of God in heaven, against harm and disgrace! I am travelling there, to Nuremberg. Done on Saint Sebastian's Day [20 January], in the year 1517.</div>
</div>
<p class="muted small">The plaintext is Early New High German (Frühneuhochdeutsch) with one Latin word, <i>Actum</i> (“done”, the usual dating formula of charters and letters).
85 of the 88 cipher signs decrypt to this text exactly as written. The other three are slips of the pen between look-alike signs: the two M's of HIMMEL are drawn with the N sign, and the N of NIRNBERG with the U sign.
St. Sebastian's Day is 20 January; in 1517 (Julian calendar) that was a {weekday}.</p>
<ol class="toc">
<li><a href="#sources">Sources and credits</a></li>
<li><a href="#transcription">Transcription, line by line</a></li>
<li><a href="#method">How it was solved (step by step)</a></li>
<li><a href="#key">Full key table</a></li>
<li><a href="#vis-sec">Visualizer: plaintext over the scan</a></li>
<li><a href="#codec">Encoder / decoder</a></li>
<li><a href="#language">Reading the German</a></li>
<li><a href="#checks">Checks and what was ruled out</a></li>
<li><a href="#open">Open questions</a></li>
</ol>
</section>

<section id="sources">
<h2>Sources and credits</h2>
<div class="twocol">
<figure class="photo"><a href="src/00000807.jpg"><img src="img/page_small.jpg" alt="whole page: inside back cover with three lines of cipher at the top"></a>
<figcaption>Scan 807 of 809 of the WLB Stuttgart copy (rear pastedown). Click for the full 2913×4082 image. Public Domain Mark 1.0.</figcaption></figure>
<div>
<ul class="notes">
<li><b>Klaus Schmeh</b>, <a href="{BLOG}">“Who can decipher the Sebald Busch cryptogram from 1517?”</a>, Cipherbrain blog, 18 Dec 2026 (saved: <a href="src/post.html">src/post.html</a>, with Schmeh's crops <a href="src/Busch-cryptogram.png">Busch-cryptogram.png</a> and <a href="src/Busch-cryptogram-visual.png">Busch-cryptogram-visual.png</a>).
Background given there: the find, by historical-fiction writer <b>Ulrich Kischko</b>; the suggested author, Nuremberg city physician <b>Sebald Busch</b>, who wrote Latin weather notes in the same almanac; Kischko's first transcription, and his failed CrypTool&nbsp;2 and pattern tests.</li>
<li><b>Comments</b> (all 7, fetched as page HTML, as <a href="src/comments_api.json">WP REST JSON</a> and as the <a href="src/comments_feed.xml">comments feed</a>):
 <ul>
 <li><a href="{cm(855)}">david</a> (18 Dec, 18:34): it is not a plain substitution in German, Italian or Latin; asks for the source.</li>
 <li><a href="{cm(856)}">Thomas</a> (18 Dec, 22:33): link to the <a href="{WLB_VIEW}">WLB Stuttgart digital copy, page 807</a>.</li>
 <li><a href="{cm(867)}">Gerry</a> (19 Dec, 08:24): the transcription is partly wrong. The “A” signs carry extra strokes, and the 9/p/q-like signs differ.</li>
 <li><a href="{cm(869)}">Gerry</a> (09:59): refined transcription <code>GAOL PECHD JFCQ EFK GAKKHO EFD OBAI / EKI QSBKIHK ASG LBD IF GAK JHKEADKOHDJ / BSCEP BK CBJ QBKC QHRBQCABKQ CBJ</code>.</li>
 <li><a href="{cm(871)}">YefimShifrin</a> (10:24): tentative decryption <code>HILW ?VTER GOTS VON HIMMEL VOR LAID / UND SCANDEN ICH WAR DO HIN GENVIRN?ERG / ACTU? AN TAG SANT SEBASTIANS TAG</code>, which is nearly all of it.</li>
 <li><a href="{cm(872)}"><b>Gerry</b></a> (10:30): <b>the complete solution</b>, with translations and the date. The way in was the long word and its neighbours: SANT SEBASTIANS TAG. He mentions using dcode.fr, guballa.de and ChatGPT along the way.</li>
 <li><a href="{cm(873)}">Klaus Schmeh</a> (11:12): “Gerry, Yefim: Thanks! Great job!”</li>
 </ul></li>
<li><b>Source image.</b> The user's file <code>00000807.jpg</code> is byte-identical (SHA-1 <code>e0435f7a…5d9e</code>) to the WLB “max” scan <a href="{WLB_MAX}">…/jpg/max/00000807.jpg</a>, URN <code>urn:nbn:de:bsz:24-digibib-kxp16859429628</code>.
Details are in <a href="results/wlb_source_metadata.txt">results/wlb_source_metadata.txt</a>.</li>
<li>No follow-up post by Schmeh existed when this page was made (the blog's search for “Busch” returns only this post).</li>
</ul>
</div></div>
</section>

<section id="transcription">
<h2>Transcription, line by line</h2>
<p class="muted small">Each word is cut from the scan. Under each word: the signs in Gerry's letter labels (plus <code>6</code> for one sign he did not separate), the plaintext, and the modern German word.
Where the written signs give something else, it is shown in orange (“written …”).</p>
{lines_html}
<h3>Three transcriptions compared</h3>
<div class="grid2">
<div>
<table><thead><tr><th>Line</th><th>This page (88 signs)</th></tr></thead><tbody>
<tr><td>1</td><td><code>{E(glyphs.lines_text()[0])}</code></td></tr>
<tr><td>2</td><td><code>{E(glyphs.lines_text()[1])}</code></td></tr>
<tr><td>3</td><td><code>{E(glyphs.lines_text()[2])}</code> + <i>ao 1517</i> in clear</td></tr>
</tbody></table>
<p class="small">The only difference from Gerry's refined transcription is the 58th sign, the B of NIRNBERG.
It is a 6/δ-like bowl with a tall stroke up to the right, unlike the three λ-signs (L), whose tall stroke goes up to the <i>left</i>.
Kischko had also given it a letter of its own (his <code>O</code>). Gerry wrote it as <code>O</code> (= L) and then counted it as a correction.</p>
</div>
<div>
<table><thead><tr><th>Source</th><th>Transcription</th></tr></thead><tbody>
<tr><td>Kischko (post)</td><td><code class="small">{E(KISCH)}</code></td></tr>
<tr><td>Gerry (#869)</td><td><code class="small">{E(GERRY)}</code></td></tr>
</tbody></table>
<p class="small">Kischko's labels differ from the sign classes in 29 of 88 places. His <code>A</code> stands for I, L, M and N alike, <code>D</code> for both F and R, <code>C</code> for both S and T, and so on.
That is why every strict 1:1 test on his text ran into contradictions. Full alignment: <a href="results/transcription_comparison.txt">results/transcription_comparison.txt</a>.</p>
</div></div>
<figure class="photo" style="margin-top:16px"><a href="results/glyph_sheet.png"><img src="results/glyph_sheet.png" alt="every occurrence of every sign, grouped by plaintext letter" style="max-width:640px"></a>
<figcaption>Every one of the 88 signs, cut from the scan and grouped by the letter it stands for (label in brackets). The two M's of HIMMEL appear in the N row (3rd and 4th tiles), because they are drawn with the N sign.
Boxes on the whole cryptogram: <a href="results/overlay.png">results/overlay.png</a>.</figcaption></figure>
</section>

<section id="method">
<h2>How it was solved (step by step)</h2>
<p>This is Gerry's route, replayed with his labels. Each step uses only letters fixed by the steps before it.</p>
<ol class="steps">
<li><b>Get the transcription right first.</b> The cursive signs fall into 18 classes (17 letters, with two forms of B) once the small details are kept apart.
The λ-family splits four ways: small ʌ, λ with a tall stroke up to the left, ʌ with a long <i>left</i> leg, and ʌ with a long <i>right</i> leg.
The loop signs split by their stem: <code>9</code> with a straight stem, <code>9</code> with a long tail swept to the left, and an e-shape.
The dotted i is kept apart from the dotless i.
With these classes the text is an ordinary simple substitution. Kischko's merged classes made it look impossible.</li>
<li><b>Crib from the date.</b> The line ends with the clear date <i>ao 1517</i>, so a dating formula is likely just before it.
Line 3 ends <code>QBKC QHRBQCABKQ CBJ</code>. The 10-sign word has the pattern 1‑2‑3‑4‑1‑6‑7‑4‑9‑1 (same sign at positions 1, 5 and 10, and at 4 and 8), which fits <b>SEBASTIANS</b>.
That gives Q=S, H=E, R=B, B=A, C=T, A=I, K=N.</li>
<li><b>Check it on its neighbours.</b> <code>QBKC</code> then reads S‑A‑N‑T (<i>sant</i>, “saint”), with no new letters needed. <code>CBJ</code> = T‑A‑? must be <b>TAG</b>, so J=G. The same word <code>CBJ</code> occurs earlier in the line too (<i>an tag</i>).</li>
<li><b>The rest of line 3.</b> <code>BK</code> = AN. <code>BSCEP</code> = A‑?‑T‑?‑? is the Latin formula <b>ACTUM</b> (“done [on]”), so S=C, E=U, P=M.
Line 3 is then <i>Actum an tag sant Sebastians tag</i>.</li>
<li><b>Line 1.</b> <code>PECHD</code> = M‑U‑T‑E‑? gives <b>MUTER</b> (D=R). <code>JFCQ</code> = G‑?‑T‑S gives <b>GOTS</b> (F=O): “Mother of God”.
<code>EFK</code> = U‑O‑N, i.e. <i>von</i>, and <code>EFD</code> = U‑O‑R, i.e. <i>vor</i> (16th-century writers used u and v interchangeably).
<code>GAKKHO</code> = ?‑I‑N‑N‑E‑? after “Mutter Gottes von …” must be <b>HIMMEL</b>, so G=H and O=L. Its two middle signs are the N sign where the M sign was meant (slip 1 and 2).
<code>OBAI</code> = L‑A‑I‑? gives <b>LAID</b> (I=D), and <code>GAOL</code> = H‑I‑L‑? gives <b>HILF</b> (L=F).</li>
<li><b>Line 2 now reads off with no new guesses:</b> <code>EKI</code> UND, <code>QSBKIHK</code> SCANDEN, <code>ASG</code> ICH, <code>LBD</code> FAR, <code>IF</code> DO, <code>GAK</code> HIN, <code>JHK</code> GEN, <code>EADK6HDJ</code> U‑I‑R‑N‑?‑E‑R‑G.
The last word, after “gen” (“towards”), is <b>Nirnberg</b>, Nuremberg in a common unrounded spelling. Its first sign is the U sign instead of the N sign (slip 3), and the unique 6-shaped sign is its B.</li>
</ol>
<p>All 17 letters are fixed, every one of the 88 signs is used, and no sign is left over or unexplained.
Gerry counted “four minor corrections (4 out of 88 symbols)”. Here it is three, because the B of NIRNBERG is read as its own B-shaped sign rather than as a mistaken L.</p>
</section>

<section id="key">
<h2>Full key table</h2>
<p class="muted small">Sign samples are cut from the scan. “Label” = Gerry's transcription letter (plus <code>6</code>). “Kischko” = the label(s) the original transcription used for the same sign. Count = occurrences among the 88 signs.</p>
<table>
<thead><tr><th>Plain</th><th>Sign</th><th>Label</th><th>Kischko</th><th>Shape</th><th class="n">Count</th></tr></thead>
<tbody>
{key_rows}</tbody></table>
<div class="grid2" style="margin-top:18px">
<div><h3>Letter → sign(s)</h3>
<table><tbody>{l2s}</tbody></table>
<p class="small muted">Letters that do not occur, so their signs are unknown: {absent}. (u/v and i/j were one letter each at the time.)</p></div>
<div><h3>Sign (label) → letter</h3>
<table><thead><tr><th>Label</th><th>Shape</th><th>Plain</th><th class="n">Count</th></tr></thead><tbody>{s2l}</tbody></table></div>
</div>
<h3>How the alphabet is built</h3>
<ul class="notes">
<li><b>Families of look-alike signs for neighbouring letters.</b> I, L, M and N (I, [K], L, M, N in the alphabet) are all one ʌ shape: small ʌ = I, λ with a tall stroke = L, ʌ with a long left leg = M, ʌ with a long right leg = N.
The loop signs serve O to T: o = O, e-shape = R, 9 with a long swept tail = S, 9 with a short straight stem = T.</li>
<li><b>Dots and strokes:</b> A = one dot, D = three dots (∴), C = stroke with a dot (i), E = stroke without a dot (ı).</li>
<li>Some signs simply look like the letter: o = O, v = U, λ ~ L.</li>
<li>Both M/N slips (HINNEL) are between mirror-image signs (long left leg vs long right leg). The NIRNBERG slip is between v (U) and its upside-down form ʌ (the N family).
That is the kind of slip someone makes when enciphering fast from a key they have not fully memorised.</li>
</ul>
</section>

<section id="vis-sec">
<h2>Visualizer: plaintext over the scan</h2>
<div class="ctrl">
<label><input type="checkbox" id="c-plain" checked> show plaintext letters</label>
<label><input type="checkbox" id="c-box"> show sign boxes</label>
<label><input type="checkbox" id="c-fix" checked> intended letters (repair the 3 slips)</label>
</div>
<div id="vis" class="showplain"><img src="img/crop.jpg" alt="the three enciphered lines"></div>
<div id="visinfo" class="muted">Hover or tap a sign: every other sign of the same class lights up.</div>
<div id="strip"></div>
</section>

<section id="codec">
<h2>Encoder / decoder</h2>
<div class="grid2">
<div>
<h3>Encipher (plaintext → signs)</h3>
<input class="t" id="enc-in" value="Hilf muter Gots uon Himmel" aria-label="plaintext to encipher">
<div id="enc-out" aria-live="polite"></div>
<div class="out" id="enc-lab"></div>
<p class="small muted">V→U and J→I as in the original. Letters with no known sign (K P Q W X Y Z) show as dashed boxes. B uses the ꝥ form from SEBASTIANS.</p>
</div>
<div>
<h3>Decipher (labels → plaintext)</h3>
<textarea id="dec-in" rows="3" aria-label="labels to decipher">GAOL PECHD JFCQ EFK GAKKHO EFD OBAI
EKI QSBKIHK ASG LBD IF GAK JHK EADK6HDJ
BSCEP BK CBJ QBKC QHRBQCABKQ CBJ</textarea>
<div class="out" id="dec-out"></div>
<p class="small muted">Labels: Gerry's letters plus <code>6</code>. Unknown labels show as <code>?</code>.</p>
<div class="out small" id="selftest"></div>
</div></div>
</section>

<section id="language">
<h2>Reading the German</h2>
<table><thead><tr><th>Plaintext</th><th>Modern German</th><th>Notes</th></tr></thead><tbody>
<tr><td>Hilf muter Gots uon Himmel</td><td>Hilf, Mutter Gottes vom Himmel</td><td>Invocation of the Virgin Mary. <i>muter</i> with one t, <i>Gots</i> = Gottes (genitive), <i>uon</i> = von (u for v).</td></tr>
<tr><td>uor laid und scanden</td><td>vor Leid und Schande(n)</td><td><i>vor</i> = “against, from” (protect from). <i>laid</i> with ai is the Upper German (Bavarian/Swabian) spelling of Leid. <i>scanden</i> = schanden, written without the h.</td></tr>
<tr><td>Ich far do hin</td><td>Ich fahre dahin</td><td><i>far</i> = fahre (“I travel”), <i>do</i> = da (“there, thither”).</td></tr>
<tr><td>gen Nirnberg</td><td>nach Nürnberg</td><td><i>gen</i> = “towards”. <i>Nirnberg</i> with i for ü is a common unrounded spelling of the period. As written, the city starts with U, see slip 3.</td></tr>
<tr><td>Actum an tag sant Sebastians tag</td><td>Geschehen am Tag Sankt Sebastians</td><td>Latin <i>Actum</i>, “done”, the usual opening of a dating clause. The word <i>tag</i> is written twice. Fabian and Sebastian's day is <b>20 January</b>; in 1517 (Julian) a {weekday}.</td></tr>
<tr><td>ao 1517</td><td>anno 1517</td><td>Written in clear after the cipher.</td></tr>
</tbody></table>
<p class="small muted">So this is a short travel prayer with a date: the writer asks Mary for protection on a journey to Nuremberg that starts on 20 January 1517.
This matches Gerry's reading, which calls it “a coded travel note containing a plea for divine protection on the journey to Nuremberg”.</p>
</section>

<section id="checks">
<h2>Checks and what was ruled out</h2>
<ul class="notes">
<li><b>Symbol-level check.</b> All 88 signs were boxed on the scan by hand (<a href="results/overlay.png">overlay</a>, <a href="results/glyphs.json">glyphs.json</a>) and every class was compared across all its occurrences (<a href="results/glyph_sheet.png">glyph sheet</a>).
The key gives one letter per sign class with no conflicts. 85/88 signs give the text as written. The 3 exceptions are the slips described above, and each is a swap between mirror-image signs.</li>
<li><b>Uniqueness.</b> A simple substitution on ~17 letters has log₂(17!) ≈ 48 bits of key. German carries roughly 3 bits of redundancy per letter, so about 16 letters of ciphertext pin the key down (the unicity distance).
88 signs is more than five times that, and the result is grammatical, sensible 16th-century German that ends on the date written in clear. A wrong key producing that is not realistic.</li>
<li><b>Vowel-dot hypothesis</b> (from the post): ruled out. Only A is a single dot. The three-dot sign is D, a consonant, and E, I, O, U have ordinary stroke signs.</li>
<li><b>Abbreviation / shorthand hypothesis</b> (9 = <i>-us</i> or <i>con-</i>): ruled out. The two 9-shaped signs are simply S and T, and no word is abbreviated.</li>
<li><b>Latin</b>: only <i>Actum</i>. The rest is German. There are no nulls, no word-division tricks and no homophones, except that B has two forms (both B's occur once each).</li>
<li><b>Blind machine solve (negative, explains the CrypTool failure).</b> <a href="work/solve_de.py">work/solve_de.py</a> runs simulated annealing with a German character 5-gram model trained on 2.6 M letters of German Gutenberg prose, keeping the word breaks.
On the refined transcription the injective solver ended in a <i>wrong</i> key, and that wrong key scored higher (−300.2) than the true one (−313.6).
The model expects modern spelling, while the text has 16th-century forms (uon, laid, scanden, far, Gots, Actum) and the 3 slips, and 88 signs is too short to outweigh that.
An unconstrained (homophonic) solver produced meaningless high-frequency letter soup, and Kischko's transcription gave nothing readable either.
With the 3 slips repaired it gets 62 of 88 signs right (HIMMEL, UON, UOR, ICH, HIN come out) but mixes up T, D, S and G.
Again the wrong key outscores the true one (−295.7 vs −302.6).
The crib <i>SANT SEBASTIANS TAG</i> next to the clear date was the real way in, as Gerry reported.
Logs: <a href="results/blind_solve_de.txt">blind_solve_de.txt</a>, <a href="results/blind_solve_de_repaired.txt">blind_solve_de_repaired.txt</a>.</li>
</ul>
<pre>{E(blind.strip())}

{E(blind_rep.strip())}</pre>
</section>

<section id="open">
<h2>Open questions</h2>
<ul class="notes">
<li><b>Who wrote it?</b> Sebald Busch is only the suspected author (Kischko). Comparing the hand with Busch's Latin weather notes in the same almanac would test that.
If the writer was the Nuremberg city physician, “ich far do hin gen Nirnberg” means he was away from Nuremberg on 20 January 1517 and about to travel home or there. Gerry also notes that the content does not prove Busch wrote it.</li>
<li><b>The 6-shaped sign.</b> Is it a second form of B, or the sign for P (Bavarian-style “Nirnperg”)? It occurs only once, and P does not occur anywhere else.</li>
<li><b>Slip 3 or a different spelling?</b> “gen Uirnberg” as written. The likeliest explanation is that the writer drew v (U) for ʌ (N). A dropped N after <i>gen</i> plus a <i>ui</i> spelling for ü (“gen Nuirnberg”) is a weaker alternative.</li>
<li><b>Where does the alphabet come from?</b> Is it a personal invention, or one of the cipher alphabets that circulated in humanist and astrological circles (Trithemius's <i>Polygraphia</i> appeared in 1518, a year later)? This was not investigated.</li>
</ul>
</section>

</main>
<footer>
Cryptogram: WLB Stuttgart R 16 Stoe 1, scan 807 (Public Domain Mark). Presented by Klaus Schmeh (Cipherbrain, 18 Dec 2026) from a find by Ulrich Kischko. Solved by Gerry, with YefimShifrin, in the blog comments on 19 Dec 2026.
Reproduced and checked on 2026-12-19. Page generated by <code>work/build_report.py</code> from <code>results/glyphs.json</code> (<code>work/glyphs.py</code>).
</footer>
<script>
const BOX = {json.dumps(vis_boxes)};
const KEY = {json.dumps(keyjs, ensure_ascii=False)};
const GIMG = {json.dumps(gimgjs)};
const ENC = {json.dumps(enc_letter)};
const vis = document.getElementById('vis'), info = document.getElementById('visinfo'), strip = document.getElementById('strip');
const els = [], lts = [], lbs = [];
for (const b of BOX) {{
  const d = document.createElement('div'); d.className = 'bx' + (b.p !== b.q ? ' slip' : '');
  d.style.left = b.x + '%'; d.style.top = b.y + '%'; d.style.width = b.bw + '%'; d.style.height = b.bh + '%';
  vis.appendChild(d); els.push(d);
  const s = document.createElement('span'); s.className = 'lb' + (b.p !== b.q ? ' slip' : ''); s.style.left = b.lx + '%'; s.style.top = b.ly + '%'; vis.appendChild(s); lbs.push(s);
}}
let lastWord = -1;
BOX.forEach((b, i) => {{
  if (lastWord !== -1 && b.w !== lastWord) strip.appendChild(document.createTextNode(' '));
  if ((i === 29 || i === 61)) strip.appendChild(document.createElement('br'));
  const s = document.createElement('span'); s.className = 'lt' + (b.p !== b.q ? ' slip' : ''); strip.appendChild(s); lts.push(s);
  lastWord = b.w;
}});
strip.appendChild(document.createTextNode('  ao 1517'));
function paint() {{
  const fix = document.getElementById('c-fix').checked;
  BOX.forEach((b, i) => {{ const ch = fix ? b.q : b.p; lbs[i].textContent = ch; lts[i].textContent = ch; }});
}}
function hl(i) {{
  const b = BOX[i];
  BOX.forEach((c, j) => {{ const on = c.l === b.l; els[j].classList.toggle('same', on); lts[j].classList.toggle('same', on); els[j].classList.toggle('cur', j === i); lts[j].classList.toggle('cur', j === i); }});
  const k = KEY[b.l], n = BOX.filter(c => c.l === b.l).length;
  info.innerHTML = '<b>Sign #' + b.n + '</b>: label <code>' + b.l + '</code>, ' + k.d + ' = <b>' + k.p + '</b> (' + n + '×)' +
    (b.p !== b.q ? ' <span style="color:#c2410c">slip: written ' + b.p + ', meant ' + b.q + '</span>' : '');
}}
els.forEach((e, i) => {{ e.addEventListener('mouseenter', () => hl(i)); e.addEventListener('click', () => hl(i)); }});
lts.forEach((e, i) => {{ e.addEventListener('mouseenter', () => hl(i)); e.addEventListener('click', () => hl(i)); }});
document.getElementById('c-plain').addEventListener('change', e => vis.classList.toggle('showplain', e.target.checked));
document.getElementById('c-box').addEventListener('change', e => vis.classList.toggle('showbox', e.target.checked));
document.getElementById('c-fix').addEventListener('change', paint);
paint();
// ---- codec
function norm(t) {{ return t.toUpperCase().replace(/Ü/g,'U').replace(/Ö/g,'O').replace(/Ä/g,'A').replace(/ß/g,'SS').replace(/V/g,'U').replace(/J/g,'I'); }}
function encLabels(t) {{ return Array.from(norm(t)).map(c => ENC[c] || (/[A-Z]/.test(c) ? '?' : c)).join(''); }}
function decLabels(t) {{ return Array.from(t).map(c => KEY[c] ? KEY[c].p : (/[A-Z0-9]/.test(c) ? '?' : c)).join(''); }}
const ei = document.getElementById('enc-in'), eo = document.getElementById('enc-out'), el = document.getElementById('enc-lab');
function renderEnc() {{
  eo.textContent = '';
  for (const c of norm(ei.value)) {{
    if (c === ' ') {{ const s = document.createElement('span'); s.className = 'sp'; eo.appendChild(s); continue; }}
    const lab = ENC[c];
    if (lab) {{ const im = document.createElement('img'); im.src = GIMG[lab].src; im.alt = c; im.title = c + ' = ' + lab; eo.appendChild(im); }}
    else if (/[A-Z]/.test(c)) {{ const s = document.createElement('span'); s.className = 'x'; s.textContent = c; s.title = 'no known sign'; eo.appendChild(s); }}
  }}
  el.textContent = encLabels(ei.value);
}}
const di = document.getElementById('dec-in'), dout = document.getElementById('dec-out');
function renderDec() {{ dout.textContent = decLabels(di.value); }}
ei.addEventListener('input', renderEnc); di.addEventListener('input', renderDec); renderEnc(); renderDec();
// self-test: decrypt the full transcription, re-encrypt, compare
(function () {{
  const lab = BOX.map(b => b.l).join(''), pt = decLabels(lab), back = encLabels(pt);
  const same = Array.from(back).filter((c, i) => c === lab[i] || (lab[i] === '6' && c === 'R')).length;
  const fixed = BOX.map(b => b.q).join('');
  const back2 = encLabels(fixed), dec2 = decLabels(back2);
  document.getElementById('selftest').textContent = 'Self-test: decrypt 88 signs → re-encrypt gives ' + same + '/88 identical labels (the 6-shaped B re-encrypts as R); ' +
    'intended text → encrypt → decrypt ' + (dec2 === fixed ? 'round-trips exactly' : 'FAILS') + '.';
}})();
</script>
</body>
</html>
'''
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(HTML)
print('index.html written', len(HTML), 'bytes; weekday', weekday)
