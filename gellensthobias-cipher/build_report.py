"""Build index.html (partial decipherment) for the gellensthobias notebook cipher.
Run: /opt/homebrew/bin/python3.11 build_report.py
Inputs: original.png, reading/glyph_ranges.json (per line: words, each a list of [x0, x1, class, letter, confidence],
x = original-image x minus 230; confidence V = checked on the page, C = context-guessed, ? = unread),
reading/reading.txt, img/by_letter_*.png, img/line_T1.jpg.
The analysis page from the unsolved stage is archived as work/build_report_unsolved.py.
"""
import os, json, html
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(os.path.join(HERE, 'original.png'))
D = json.load(open(os.path.join(HERE, 'reading', 'glyph_ranges.json'), encoding='utf8'))
READ = [l.rstrip('\n') for l in open(os.path.join(HERE, 'reading', 'reading.txt'), encoding='utf8') if l.strip() and not l.startswith('#')]
os.makedirs(os.path.join(HERE, 'img', 'read'), exist_ok=True)

def center(line):
    if line == 'T1': return 590, 0
    if line == 'T2': return 825, 0
    k = int(line[1:]) - 1
    return 1100 + 130 * k, (0.0 if k < 14 else 0.045)

COL = {'V': (40, 125, 40), 'C': (20, 120, 220), '?': (40, 40, 200)}
def line_figure(line):
    c, s = center(line)
    words = D[line]
    xs = [g[0] for w in words for g in w[1]] + [g[1] for w in words for g in w[1]]
    a, b = max(0, min(xs) - 30), max(xs) + 30
    X0, X1 = 230 + a, min(230 + b, im.shape[1])
    crop = np.zeros((200, X1 - X0, 3), np.uint8)
    for x in range(X0, X1):
        yc = int(round(c + s * (x - 300))); crop[:, x - X0] = im[yc - 115:yc + 85, x]
    out = np.vstack([crop, np.full((62, crop.shape[1], 3), 255, np.uint8)])
    for word, gl in words:
        for (x0, x1, code, let, conf) in gl:
            cv2.line(out, (x0 - a, 200), (x0 - a, 212), (170, 170, 170), 1)
            cv2.putText(out, let if let and let != '?' else '?', (x0 - a + 4, 245), cv2.FONT_HERSHEY_SIMPLEX, 0.95, COL.get(conf, (0, 0, 0)), 2)
    out = cv2.resize(out, None, fx=0.62, fy=0.62, interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(HERE, 'img', 'read', f'{line}.jpg'), out, [cv2.IMWRITE_JPEG_QUALITY, 84])

for ln in D: line_figure(ln)

# ---- reading, styled: checked words plain, context-guessed words orange, unread '?' grey ----
def styled(text):
    out = []
    for tok in text.split(' '):
        if tok.endswith('[C]') or tok.endswith('[C?]'):
            out.append(f'<span class="cg">{html.escape(tok.split("[")[0])}</span>')
        elif set(tok) <= set('?'):
            out.append(f'<span class="un">{html.escape(tok)}</span>')
        else:
            out.append(html.escape(tok).replace('?', '<span class="un">?</span>'))
    return ' '.join(out)
read_rows = ''.join(f'<tr><td class="n">{html.escape(l.split(":")[0])}</td><td class="rd">{styled(l.split(": ", 1)[1])}</td></tr>' for l in READ)

n_words = sum(len(ws) for ws in D.values()) + 3       # + 3 unread title words (T1)
n_checked = sum(1 for ws in D.values() for w, gl in ws if all(g[4] == 'V' for g in gl))
n_unread = sum(1 for ws in D.values() for w, gl in ws if all(g[3] in ('', '?') for g in gl)) + 3
n_partial = n_words - n_checked - n_unread

ALPHA = [
 ('a', 'round or pointed single hump (∩, λ)'), ('b', 'flat-topped box (Π), plain'), ('c', 'cursive x (α-like)'),
 ('d', 'box (Π) with flared feet and an underbar'), ('e', 'tall M-like η with a long right leg'),
 ('g', 'hourglass (Ɪ) with an underbar'), ('h', 'big cross (X)'), ('i', 'ι (stroke with a hooked foot)'),
 ('l', 'small loop with a rising tail (one sure instance)'), ('m', 'two hooks (ɾɾ)'), ('n', 'one rising hook (ɾ)'),
 ('o', 'closed oval, or an e-like loop'), ('p', 'hourglass (Ɪ) without underbar'),
 ('r', 'arc over the top ending in a small loop at the bottom'), ('s', 'Ω'), ('t', 'tall stem with a kink (ʀ)'),
 ('u', 'double hump at x-height'), ('v', 'hump with a small loop at its top'), ('w', 'ɔ + hook + cup'), ('y', '≺'),
]
alpha_rows = ''.join(f'<tr><td class="mono big">{l}</td><td>{html.escape(d)}</td></tr>' for l, d in ALPHA)
figs = ''.join(f'<figure class="ln"><figcaption>{ln}</figcaption><img src="img/read/{ln}.jpg" alt="line {ln} with letters" loading="lazy"></figure>'
               for ln in D)

PAGE = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>gellensthobias notebook cipher: English in an invented cursive (partly read)</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#2f7d4f;--good-soft:#e1f1e7;--cg:#c2410c;--warn:#a16207;--warn-soft:#fbefd0;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme: dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--cg:#f0915a;--warn:#e0b050;--warn-soft:#3a3018}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1100px;margin:0 auto;padding:0 24px}} header{{padding-top:28px}} main{{padding-bottom:80px}}
h1{{font-size:26px;margin:0 0 4px}} h1 .sub{{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}}
h2{{font-size:20px;margin:0 0 6px}} section{{margin-top:38px}} a{{color:var(--accent)}} p{{margin:6px 0 10px}}
.status{{display:inline-block;background:var(--warn-soft);color:var(--warn);border:1px solid var(--warn);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:12px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}} .card b{{display:block;font-size:12px;color:var(--accent);text-transform:uppercase;letter-spacing:.04em}} .card .big{{font-size:20px;font-weight:650}}
table{{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px}}
th,td{{padding:5px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}} td.n{{color:var(--muted);font:12.5px var(--mono)}}
th{{background:var(--soft);font-size:12.5px;color:var(--muted);font-weight:600}}
td.rd{{font:600 17px/1.5 var(--mono);letter-spacing:.02em}} .cg{{color:var(--cg)}} .un{{color:var(--muted);font-weight:400}}
.mono{{font-family:var(--mono)}} td.big{{font-size:18px;font-weight:700}} .muted{{color:var(--muted)}} .small{{font-size:13px}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;align-items:start}} @media (max-width:820px){{.twocol{{grid-template-columns:1fr}}}}
figure{{margin:8px 0}} figure img{{max-width:100%;border:1px solid var(--line);border-radius:6px;background:#fff}} figure figcaption{{font-size:13px;color:var(--muted)}}
figure.ln{{margin:10px 0}} figure.ln figcaption{{font:700 12.5px var(--mono)}}
.callout{{border-left:4px solid var(--accent);background:var(--soft);border-radius:0 8px 8px 0;padding:10px 14px;margin:12px 0}}
ul li{{margin:4px 0}}
</style>
</head>
<body>
<header>
<h1>gellensthobias notebook cipher<span class="sub">Pencil text in an invented cursive alphabet on a squared notebook page. Posted as
“Deciphering this is probs fairly easy for…” by u/gellensthobias on <a href="https://www.reddit.com/r/Cipher/comments/1y6epwc/deciphering_this_is_probs_fairly_easy_for/">r/Cipher</a>
and <a href="https://www.reddit.com/r/secretCodes/comments/1y6epmo/deciphering_this_is_probs_fairly_easy_for/">r/secretCodes</a></span></h1>
<div class="status">Partly deciphered: English, one invented glyph per letter. The alphabet is recovered; about a third of the words are still unread.</div>
</header>
<main>
<section>
<h2>Summary</h2>
<p>The text is ordinary English. Each letter is written with one invented cursive glyph, and the glyphs join up the way handwriting does. The opening reads
<b>“The hardest thing about writing a…”</b>, so the page appears to be the writer talking about writing in this alphabet:
<b>“…another thing… and this is not …able with alot more practice, because I have the … problem with… you have… here, I…”</b>.
Many words in the middle of lines are long runs of near-identical hooks and humps (n, m, u, a, w, i are all built from them). In this photo they can't yet be split into letters reliably.</p>
<div class="cards">
<div class="card"><b>Words checked on the page</b><div class="big">{n_checked} of {n_words}</div><div class="small muted">every letter matches the same glyph elsewhere</div></div>
<div class="card"><b>Partly read / context-guessed</b><div class="big">{n_partial}</div><div class="small muted">shown in orange below</div></div>
<div class="card"><b>Unread</b><div class="big">{n_unread}</div><div class="small muted">mostly long hook-and-hump runs</div></div>
<div class="card"><b>Key check</b><div class="big">p = 0.0005</div><div class="small muted">a key built from one line reads 10 of 11 other words</div></div>
</div>
</section>

<section>
<h2>Reading</h2>
<p class="small muted">Black: read from the glyphs and consistent across the page. <span class="cg">Orange</span>: guessed from context, with letters that fit the
alphabet. <span class="un">?</span> = unread letter. Line numbers follow the page (T1–T2 = title lines, L01–L21 = body).</p>
<table>{read_rows}</table>
</section>

<section>
<h2>The alphabet</h2>
<div class="twocol">
<div>
<table><tr><th>letter</th><th>glyph</th></tr>{alpha_rows}</table>
<p class="small muted">Not seen in the readable part: f, j, k, q, x, z. Unexplained: two title-only shapes (a J-like hook and Ӿ), a 6-like shape, and some dots and
acute strokes above letters. The short bars between lines belong to the line above them. They are underbars that turn the hourglass p into g and the box b into d.</p>
</div>
<div>
<figure><img src="img/by_letter_1.png" alt="Instances of h, e, t and s"><figcaption>Every checked instance of h, e, t, s (crops are cut automatically and some are off-centre).</figcaption></figure>
</div>
</div>
<figure><img src="img/by_letter_2.png" alt="Instances of a, i, n, o, b, u, c, r, d, v, y, w"><figcaption>a, i, n, o, b, u, c, r, d, v, y, w.</figcaption></figure>
<figure><img src="img/by_letter_3.png" alt="Instances of m, g, p, y, o, l, r, d"><figcaption>m (two hooks), g and p (hourglass with / without underbar), y, o as an e-like loop, l, r, d.</figcaption></figure>
</section>

<section>
<h2>Evidence the key is right</h2>
<ul>
<li><b>Held-out words.</b> A key was built from line 13 alone (“because I have the”). Every other word on the page written only with those glyphs was then decoded.
10 of the 11 come out as English words (the ×2, as, I ×2, a, has, be, this, is). A random key over the same glyphs does that well 5 times in 10,000 (p = 0.0005).
In 5,000 shuffled copies of the text, none got 10; the average was 2.9 of 5.1 decodable words.</li>
<li><b>Repeats.</b> “with” (lines 6, 11, 15), “the” (×3) and “you” (×2) are written with the same glyphs each time.</li>
<li><b>Predictions.</b> m = two hooks (from “amount”) and y = ≺ (from “you”) predict “my” in lines 7 and 20. r (from “another”) predicts “here” in line 18 and fits
“more” and “writing”. The underbar rule (hourglass + underbar = g, without = p) holds in all 7 places it can be checked.</li>
</ul>
<p class="small muted">Why it resisted a plain substitution solver: the first transcription split m (two hooks) into two letters and merged several hook and hump letters into one class.
That changed the letter count of most words, so no language fitted. The remaining unread words have the same problem, and a solver can't fix it from this photo.</p>
</section>

<section>
<h2>Line by line</h2>
<p class="small muted">Each line with the letter under each glyph (green = checked, orange = context-guessed, red ? = unread). The first title line (T1) is entirely unread:</p>
<figure class="ln"><figcaption>T1</figcaption><img src="img/line_T1.jpg" alt="title line 1"></figure>
{figs}
</section>

<section>
<h2>Still open</h2>
<ul>
<li>Splitting the long hook-and-hump runs into letters (lines 3–4, 6–9, 14–16, 19–21 and the title).</li>
<li>Whether u (double hump) and l are really different shapes: “alot” in line 11 needs l to look like u.</li>
<li>The p in “cope” (line 21) looks like the b box.</li>
<li>A sharper photo, or the writer's alphabet chart, would settle most of these.</li>
</ul>
</section>

<section>
<h2>Files</h2>
<p class="small"><code>reading/glyph_ranges.json</code>: per line, each word with its glyphs (x-range, class, letter, confidence). <code>reading/reading.txt</code>: the reading.
<code>reading/transcription_v4.txt</code> and <code>reading/heldout.py</code>: the held-out key test (needs the hermitdave FrequencyWords <code>en_50k.txt</code>).
<code>build_report.py</code>: this page. <code>original.png</code>: the photo. The earlier unsolved analysis is in <code>work/</code>.</p>
</section>
</main>
</body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf8').write(PAGE)
print('words', n_words, 'checked', n_checked, 'partial', n_partial, 'unread', n_unread)
