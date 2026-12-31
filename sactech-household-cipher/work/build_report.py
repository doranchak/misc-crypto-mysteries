#!/usr/bin/env python3
"""Build ../index.html and ../transcription.txt for the sactech household
cipher from reading_data.py (glyph boxes), dashes.json (measure_dashes.py),
uniqueness.json (uniqueness.py) and variant_check.json (variant_check.py).
Run from this folder:  python3 build_report.py
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reading_data import LINES, glyphs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = 'img/decrypt.jpg'
IMW, IMH = 762, 380
E = html.escape

dashes = json.load(open(os.path.join(HERE, 'dashes.json')))
uniq = json.load(open(os.path.join(HERE, 'uniqueness.json')))
variant = json.load(open(os.path.join(HERE, 'variant_check.json')))

# ---------------------------------------------------------------- key data
# letter -> (tokens, how the glyph is made from the letter, status)
KEY = [
    ('A', '⊦', 'An A with its right leg missing: one slanted stroke and the crossbar.', 'forced (4 times)'),
    ('B?', '3', 'Only once. By the same rule it would be a B with its upright stroke removed, leaving the two bowls. B is not confirmed, but it is the best candidate (see <a href="#three">the lone “3”</a>).', 'unknown; B is the best guess'),
    ('C', 'Cⁿ', 'A C with a small arch after it.', 'forced by INSURAN·E'),
    ('E', '‾', 'The middle bar of an E: a short dash written <i>high</i>, 11–15 px above the ruled line.', 'forced (5 times)'),
    ('G', '‡', 'An upright stroke with a short bar near the top and a longer bar slanting off to the lower left. The little hook under it in the 2013 key image is the top of the A in “Apply” on the next line.', 'context only: ?ET could also be YET, MET, BET, JET, WET'),
    ('I', '·', 'The dot of a lowercase i, written at mid height (12 px above the line).', 'forced by ·NSURANCE'),
    ('L', '_', 'The bottom bar of an L: a longer dash <i>on</i> the ruled line, 2–6 px above it.', 'forced (5 times)'),
    ('N', 'Γ', 'The left stroke of an N with the start of its diagonal, drawn as a Γ.', 'forced (2 times)'),
    ('O', '()', 'An O split into two halves.', 'forced (3 times)'),
    ('P', 'ɸ ρ', 'A P drawn as a loop on a stroke. Line 1 uses a full ɸ (stroke through a loop); lines 2–3 use ρ. The word search finds no solution unless the two forms are the same letter.', 'forced (5 times, 2 forms)'),
    ('R', 'D', 'An R without its leg: what is left is the upright stroke and the bowl, which looks like a D.', 'forced (2 times)'),
    ('S', 'ξ ε', 'An S with its bottom half flipped, so it looks like ε. In PASSPORT it is taller, with a tail (ξ).', 'forced (5 times, 2 forms)'),
    ('T', '*', 'An asterisk with a lowercase t’s cross inside it.', 'forced (4 times)'),
    ('U', '⋏', 'An upside-down U (∩) with a stem on top. In USA (line 1) it has an extra tick and a crossbar.', 'forced (2 times, 2 forms)'),
    ('V', '∿', 'A wave. The dot under it in the 2013 key image is the tip of the stem of the U in INSURANCE, on the line below.', 'forced by LE·ELS'),
]
TOK2LET = {'ɸ': 'P', 'ρ': 'P', '⊦': 'A', 'ξ': 'S', 'ε': 'S', '()': 'O', 'D': 'R', '*': 'T', '⋏': 'U',
           '_': 'L', '‾': 'E', '3': 'B', '∿': 'V', '‡': 'G', '·': 'I', 'Γ': 'N', 'Cⁿ': 'C'}


def sprite(box, s=1.6, cls='g', title=''):
    x0, y0, x1, y1 = box
    w, h = (x1 - x0) * s, (y1 - y0) * s
    st = (f"width:{w:.0f}px;height:{h:.0f}px;background-image:url({IMG});"
          f"background-size:{IMW*s:.0f}px {IMH*s:.0f}px;background-position:-{x0*s:.0f}px -{y0*s:.0f}px")
    t = f' title="{E(title)}"' if title else ''
    return f'<span class="{cls}" style="{st}"{t}></span>'


all_glyphs = list(glyphs())
by_letter = {}
for li, k, tok, let, box in all_glyphs:
    by_letter.setdefault(let, []).append((li, k, tok, box))

# ------------------------------------------------------- decipherment lines
PLAIN = ['PASSPORT USA', 'LB LEPTO LEVELS', 'GET LAPTOP INSURANCE']
BOXES = {(li, k): box for li, k, tok, let, box in glyphs()}
dlines = []
for li, line in enumerate(LINES):
    cells, k = [], 0
    for g in line:
        if g is None:
            cells.append('<span class="gap"></span>')
            continue
        tok, let, x0, x1 = g
        lab = 'B?' if tok == '3' else let
        cls = 'c tent' if tok == '3' else 'c'
        cells.append(f'<span class="{cls}" data-l="{E(let)}" data-id="{li}-{k}">{sprite(BOXES[(li, k)], 1.7, title=tok + " = " + lab)}'
                     f'<span class="lab">{E(lab)}</span><span class="tok">{E(tok)}</span></span>')
        k += 1
    dlines.append(f'<div class="dline"><span class="ln">{li+1}</span>{"".join(cells)}</div>')

# ------------------------------------------------------------- overlay boxes
over = []
for li, k, tok, let, (x0, y0, x1, y1) in all_glyphs:
    lab = 'B?' if tok == '3' else let
    over.append(f'<span class="ob" data-l="{E(let)}" data-id="{li}-{k}" style="left:{x0/IMW*100:.3f}%;top:{y0/IMH*100:.3f}%;'
                f'width:{(x1-x0)/IMW*100:.3f}%;height:{(y1-y0)/IMH*100:.3f}%" title="{E(tok)} = {E(lab)}"><b>{E(lab)}</b></span>')

# ------------------------------------------------------------------ key table
krows = []
for let, toks, how, status in KEY:
    L = 'B' if let == 'B?' else let
    occ = ''.join(f'<span class="c" data-id="{li}-{k}">{sprite(box, 1.2, title=tok)}</span>' for li, k, tok, box in by_letter.get(L, []))
    n = len(by_letter.get(L, []))
    krows.append(f'<tr data-k="{E(L)}"><td class="L">{E(let)}</td><td class="tk">{E(toks)}</td><td class="occ">{occ}</td>'
                 f'<td class="n">{n}</td><td>{how}</td><td class="st">{E(status)}</td></tr>')
total = len(all_glyphs)

# --------------------------------------------------------------- dash table
drows = []
for d in sorted(dashes['dashes'], key=lambda d: (d['line'], d['x'])):
    word = {(2, 0): 'L·', (2, 2): 'LEPTO', (2, 3): 'LEPTO', (2, 7): 'LEVELS', (2, 8): 'LEVELS', (2, 10): 'LEVELS',
            (2, 11): 'LEVELS', (3, 1): 'GET', (3, 3): 'LAPTOP', (3, 17): 'INSURANCE'}.get((d['line'], d['k']), '')
    cls = 'hiE' if d['letter'] == 'E' else 'loL'
    drows.append(f'<tr class="{cls}"><td>{d["line"]}</td><td>{E(word)}</td><td class="n">{d["x"]}</td><td class="n">{d["height"]:.1f}</td>'
                 f'<td class="n">{d["length"]}</td><td class="L2">{d["letter"]}</td></tr>')
Lh = [d['height'] for d in dashes['dashes'] if d['letter'] == 'L']
Eh = [d['height'] for d in dashes['dashes'] if d['letter'] == 'E']

# --------------------------------------------------------- uniqueness table
def sol_list(key):
    v = uniq[key]
    return v['vocab'], v['n_solutions'], [' '.join(w for w in t['words'] if w != '..') for t in v['top']]

v1000, n1000, s1000 = sol_list('minfreq1000_share')
v100, n100, s100 = sol_list('minfreq100_share')
gwords = [s.split()[3] for s in s100]
varr = variant['minfreq1000']['distinct_without_G']
varr100 = variant['minfreq100']['distinct_without_G']
usa_alts = sorted({s.split()[1] for s in varr100})

THREE = [('LB', 12240), ('LM', 1641), ('LW', 1525), ('LH', 1337), ('LF', 1115), ('LJ', 1070), ('LD', 1046), ('LX', 897),
         ('LY', 622), ('LK', 474), ('LZ', 393), ('LQ', 83)]
trows = ''.join(f'<tr><td><code>{a}</code></td><td class="n">{b:,}</td></tr>' for a, b in THREE)

# ---------------------------------------------------------- transcription
tr_lines = []
for li, line in enumerate(LINES):
    words, cur = [], []
    for g in line:
        if g is None:
            words.append(cur); cur = []
        else:
            cur.append(g[0])
    words.append(cur)
    tr_lines.append(' / '.join(' '.join(w) for w in words))
ASCII2013 = ['oteeo()d* yet', '_3 _-p*() _-r.-_e', 'j-* _tf*()f .TeydtTc-']
with open(os.path.join(ROOT, 'transcription.txt'), 'w') as f:
    f.write('sactech household cipher (Cipher Mysteries, 24 Feb 2013): transcription\n')
    f.write('Image: img/decrypt.jpg (762x380), the three lines inside the hand-drawn loop.\n\n')
    f.write('Glyph tokens (space = next glyph, " / " = word gap):\n')
    for li, t in enumerate(tr_lines):
        f.write(f'  {li+1}. {t}\n')
    f.write('\nToken -> letter:\n')
    for t, l in TOK2LET.items():
        f.write(f'  {t:3s} = {l}{" (tentative)" if t == "3" else ""}\n')
    f.write('\nDecoded:\n')
    for li, p in enumerate(PLAIN):
        f.write(f'  {li+1}. {p}\n')
    f.write('\n"LB": the "3" glyph occurs once; B is the best candidate, not confirmed.\n')
    f.write('\nDave Oranchak\'s 2013 ASCII transcription (Evernote note "sactech cipher"):\n')
    for a in ASCII2013:
        f.write(f'  {a}\n')
    f.write('  (o = phi-P, t = A, e = S, () = O, d = R, * = T, y = U, _ = L, - = E, p/f = rho-P,\n'
            '   r. = V, j = G, . = I, T = N, c = C, 3 = unknown)\n')

# glyph sprite data for the encoder (first occurrence per token)
first = {}
for li, k, tok, let, box in all_glyphs:
    first.setdefault(tok, box)
enc_data = {t: first[t] for t in first}
enc_data['⋏'] = list(by_letter['U'][1][3])   # plain U from line 3 (line 1 has the barred form)

# ----------------------------------------------------------------- page
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The sactech household cipher (2013): PASSPORT USA / LB LEPTO LEVELS / GET LAPTOP INSURANCE</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#6b3fa0;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
  --hl:#f4c542;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#c4a0ec;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1120px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:26px;margin:0 0 6px;letter-spacing:-.01em}}
.sub{{color:var(--muted);font-size:14px}}
h2{{font-size:21px;margin:0 0 8px}}
h3{{font-size:16px;margin:20px 0 6px}}
section{{margin-top:40px}}
a{{color:var(--blue)}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
.answer{{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:16px 22px;
  font:600 21px/1.65 var(--mono);letter-spacing:.05em;white-space:pre-line}}
.answer .q{{color:var(--warn)}}
nav.toc{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 18px;margin-top:18px;font-size:14px}}
nav.toc ol{{margin:6px 0;padding-left:22px;columns:2;column-gap:40px}}
@media (max-width:700px){{nav.toc ol{{columns:1}}}}
ul.ref li,ol.steps li,ul.notes li{{margin:6px 0}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:10px 0}}
/* overlay */
.stage{{position:relative;max-width:762px;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}}
.stage img{{display:block;width:100%;height:auto}}
.ob{{position:absolute;border:1px solid rgba(107,63,160,.0);border-radius:3px;cursor:default}}
.ob b{{position:absolute;left:50%;top:-2px;transform:translate(-50%,-100%);font:700 13px var(--mono);color:#fff;background:#6b3fa0;
  padding:0 3px;border-radius:3px;display:none;pointer-events:none}}
.stage.show .ob{{border-color:rgba(107,63,160,.55);background:rgba(107,63,160,.06)}}
.stage.show .ob b{{display:block;top:auto;bottom:-15px;transform:translate(-50%,0);background:rgba(107,63,160,.85)}}
.ob:hover,.ob.hit{{border-color:var(--hl)!important;background:rgba(244,197,66,.25)!important}}
.ob:hover b{{display:block}}
.ctl{{margin:8px 0;font-size:14px;display:flex;gap:16px;flex-wrap:wrap;align-items:center}}
/* decipherment */
.dline{{display:flex;flex-wrap:wrap;align-items:flex-end;gap:10px 0;padding:12px 0 10px;border-bottom:1px solid var(--line)}}
.dline .ln{{width:26px;color:var(--muted);font-size:12px;align-self:center}}
.gap{{display:inline-block;width:26px}}
.c{{display:inline-flex;flex-direction:column;align-items:center;margin:0 1px}}
.g{{display:block;background-repeat:no-repeat;background-color:#fff;border-radius:3px}}
.lab{{font:700 17px var(--mono);color:var(--accent);height:22px;line-height:22px}}
.tok{{font:12px var(--mono);color:var(--muted);height:16px}}
.c.tent .lab{{color:var(--warn)}}
.c.hit .g{{outline:3px solid var(--hl);outline-offset:-1px}}
.c.hit .lab{{background:var(--hl);color:#222;border-radius:3px;padding:0 3px}}
/* tables */
table{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}}
th,td{{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}}
th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
tr:last-child td{{border-bottom:0}}
tr[data-k]:hover{{background:var(--soft)}}
td.L{{font:700 20px var(--mono);color:var(--accent);width:48px;text-align:center}}
td.tk{{font:16px var(--mono);white-space:nowrap}}
td.occ .c{{margin:1px}}
td.st{{font-size:13px;color:var(--muted);width:170px}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums}}
td.L2{{font:700 16px var(--mono)}}
tr.hiE td.L2{{color:var(--accent)}} tr.loL td.L2{{color:var(--blue)}}
.narrow{{max-width:640px}}
table.ft .g{{display:inline-block;vertical-align:middle;margin-right:8px}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:start}}
@media (max-width:820px){{.cols{{grid-template-columns:1fr}}}}
/* encoder */
textarea,input[type=text]{{width:100%;font:15px var(--mono);padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}}
.out{{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px;min-height:44px;font:16px var(--mono);white-space:pre-wrap;word-break:break-word}}
.encg{{display:flex;flex-wrap:wrap;align-items:flex-end;gap:8px 0;background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px;min-height:60px}}
.ph{{display:inline-flex;align-items:center;justify-content:center;width:26px;height:54px;border:1px dashed #b9b2a3;border-radius:3px;color:#999;font:13px var(--mono);margin:0 1px}}
.wgap{{display:inline-block;width:22px}}
footer{{max-width:1120px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}}
</style>
</head>
<body>
<header>
<h1>The sactech household cipher (2013)</h1>
<div class="sub">Posted on <a href="https://ciphermysteries.com/about#comment-199595">Nick Pelling’s Cipher Mysteries</a> on 24 February 2013 by
<b>sactech</b>, as a cipher “used allot in my household” that he had not been able to crack (his <a href="https://web.archive.org/web/20130305002025/http://jefferyjohnson.net/crack-this-cipher/">blog post “crack this cipher”</a>, archived).
Dave Oranchak answered the next day with a simple-substitution solution and a <a href="https://zodiackillerciphers.com/images/sactech/">key page</a>.
This page checks that solution again from the scan, in December 2026.</div>
<div class="status">Confirmed: a home-made letter-fragment alphabet (simple substitution); one glyph still open</div>
<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#verdict">Verdict</a></li>
<li><a href="#note">The note: interactive reading</a></li>
<li><a href="#decoded">Glyph-by-glyph decipherment</a></li>
<li><a href="#key">Key: 15 letters, 17 glyph forms</a></li>
<li><a href="#dashes">Check 1: E and L dash heights</a></li>
<li><a href="#dict">Check 2: dictionary search</a></li>
<li><a href="#three">Check 3: the lone “3”</a></li>
<li><a href="#forms">Check 4: two hands, or two styles?</a></li>
<li><a href="#meaning">What the three lines mean</a></li>
<li><a href="#tool">Encoder / decoder</a></li>
<li><a href="#sources">Sources and people</a></li>
<li><a href="#files">Files</a></li>
</ol></nav>
</header>
<main>

<section id="verdict">
<h2>1. Verdict</h2>
<div class="answer">PASSPORT USA
L<span class="q">B</span> LEPTO LEVELS
GET LAPTOP INSURANCE</div>
<p>The 2013 solution holds up. Every refinement below makes it stronger, except that the single “3” glyph is still unknown.</p>
<ul class="notes">
<li><b>The long words are forced.</b> A search of a 114,490-word vocabulary for every consistent letter assignment finds only
PASSPORT · USA · LEVELS · LAPTOP · INSURANCE (<a href="#dict">check 2</a>). The only freedom left is the one-off glyph of GET, which could also be YET, MET, BET, JET or WET.
Once the key is fixed, the middle word of line 2 has to be LEPTO; there is no choice in it.</li>
<li><b>E and L are measured, not guessed.</b> The four L dashes sit 2.0–5.8 px above the ruled line and the five E dashes 11.1–14.6 px, with nothing in between.
The L dashes are also longer (13–20 px against 5–12 px). So line 2 is L·&nbsp;LEPTO&nbsp;LEVELS and not, for example, E·&nbsp;ELPTO (<a href="#dashes">check 1</a>).</li>
<li><b>The two P glyphs are one letter.</b> If ɸ and ρ had to be different letters, no solution exists at all. Line 1 also writes S and U in fancier forms (tall ξ, barred ⋏) than lines 2–3, so these look like two writing styles rather than deliberate homophones (<a href="#forms">check 4</a>).</li>
<li><b>Two marks in the 2013 key images came from the neighbouring lines.</b> The dot under the V glyph is the tip of the stem of the U in INSURANCE, on the line below. The hook under the G glyph is the top of the A in “Apply”.
So V is a plain wave ∿ and G is a stem with two bars.</li>
<li><b>“L?” is most likely “LB”.</b> The glyph is a 3. The alphabet makes letters from pieces of themselves (E = middle bar, L = bottom bar, I = dot, R = R without its leg),
and by that rule a 3 is a B with its upright stroke removed. LB is also 7–10× more frequent than any other “L + unused letter” token (<a href="#three">check 3</a>). This is still only a best guess.</li>
<li><b>bdid1dr’s 2013 idea “KLEPTO” does not fit.</b> It would need a K glyph directly in front of LEPTO. The glyph before the word gap is the 3, which follows an L.</li>
</ul>
</section>

<section id="note">
<h2>2. The note: interactive reading</h2>
<p class="small muted">The planner page as sactech scanned it (<code>decrypt.jpg</code>, 762×380). The cipher is the three lines inside the hand-drawn loop,
between the plain-text to-do items “Order MK Cleanser” and “Apply for jobs”. Hover a glyph to see its letter.</p>
<div class="ctl"><label><input type="checkbox" id="showall"> show all letters</label>
<span class="muted small">Hover any row of the key table to highlight that letter everywhere.</span></div>
<div class="stage" id="stage"><img src="{IMG}" alt="Planner page: Pay increments of Dental Bill ($307), Order MK Cleanser, three lines of glyphs, Apply for jobs, Tithes, Pay mazda insurance">{"".join(over)}</div>
</section>

<section id="decoded">
<h2>3. Glyph-by-glyph decipherment</h2>
<p class="small muted">Each glyph is cut from the scan. Under it are its letter and the token used in the <a href="transcription.txt">transcription</a>. The amber letter is the tentative B.</p>
{"".join(dlines)}
<p class="small muted">Transcription: <code>{E(tr_lines[0])}</code> · <code>{E(tr_lines[1])}</code> · <code>{E(tr_lines[2])}</code></p>
</section>

<section id="key">
<h2>4. Key: 15 letters, 17 glyph forms</h2>
<p class="small muted">{total} glyphs in total. Each glyph is made from a <b>piece of its letter</b>. Dave’s 2013 page already pointed this out for A, C, E, I, L, O, P, R, S, T and U;
B, G, N and V are described here for the first time.</p>
<table>
<tr><th>Letter</th><th>Token</th><th>Every occurrence in the note</th><th class="n">n</th><th>How the glyph is built</th><th>Status</th></tr>
{"".join(krows)}
</table>
<p class="small muted">Not seen in the note: D, F, H, J, K, M, Q, W, X, Y, Z (and B, unless the 3 is B).</p>
<p class="small muted"><b>Cipher type and generator.</b> This is a simple substitution in a home-made symbol alphabet whose glyphs are look-alike pieces of the letters.
The type is already in the <code>kryptos/ciphers/cipher-generator</code> collection as <code>coll_symbol_alphabet</code> (“Symbol Alphabet (glyph tokens)”: symbol-alphabet, lookalike-glyphs, simple-substitution).
Given the custom table <code>A=⊦ B=3 C=Cⁿ E=‾ G=‡ I=· L=_ N=Γ O=() P=ρ R=D S=ε T=* U=⋏ V=∿</code> (with placeholders for the unseen letters), it reproduces line 3 token for token, so no new type was added.</p>
</section>

<section id="dashes">
<h2>5. Check 1: E and L dash heights</h2>
<div class="cols"><div>
<p>E is a dash written high and L a dash written on the line, so dash height is all that separates the two letters. Line 2 depends on telling them apart.
The page’s printed rules are grey and the ink is purple. That lets <code>work/measure_dashes.py</code> fit each ruled line on its own (12–25 points per line, slope −0.029)
and measure each dash’s ink centroid against it. The dash is taken as the flattest ink blob in its box, so strokes from the lines above and below are excluded.</p>
<p><b>Result:</b> L = {min(Lh):.1f}–{max(Lh):.1f} px above the rule; E = {min(Eh):.1f}–{max(Eh):.1f} px. The gap is clean, about 5 px wide.
The I-dot of INSURANCE sits at 12.4 px, at the same height as the E dashes, as you would expect for a lowercase i’s dot.</p>
</div><div>
<table class="narrow">
<tr><th>Line</th><th>Word</th><th class="n">x</th><th class="n">height (px)</th><th class="n">length</th><th>Reading</th></tr>
{"".join(drows)}
</table></div></div>
</section>

<section id="dict">
<h2>6. Check 2: dictionary search</h2>
<p><code>work/uniqueness.py</code> treats each glyph as an unknown symbol and searches a word list (practicalcryptography English word counts)
for every combination of words that gives the six testable words (all except “L3” and LEPTO) a single consistent key, with distinct symbols getting distinct letters.
LEPTO is not in the word list, and L3 contains the unknown glyph, so both are read off the key afterwards.</p>
<table class="narrow">
<tr><th>Vocabulary</th><th>ɸ and ρ may share a letter</th><th>ɸ and ρ must differ</th></tr>
<tr><td>{v1000:,} words (count ≥ 1,000)</td><td>{n1000} solutions</td><td>0</td></tr>
<tr><td>{v100:,} words (count ≥ 100)</td><td>{n100} solutions</td><td>0</td></tr>
</table>
<p>All {n100} solutions read <b>PASSPORT USA … LEVELS / ?ET LAPTOP INSURANCE</b>. They differ only in the one-off G glyph, which gives {", ".join(gwords)}, ranked by word frequency.
GET is the most frequent and the only one that makes a to-do item.
With the key from these words, line 2’s middle word comes out as L-E-P-T-O, and the first word as L + the unknown glyph.</p>
<p><b>Robustness:</b> <code>work/variant_check.py</code> also treats line 1’s fancier forms (tall ξ, barred ⋏, ɸ) as separate symbols that may or may not equal the short forms.
PASSPORT, LEVELS, LAPTOP and INSURANCE stay forced, and only the first letter of “?SA” opens up: {", ".join(usa_alts)}.
USA is the reading that goes with PASSPORT. The barred glyph also has the same core as the U in INSURANCE: an arch with a stem rising from its top.</p>
</section>

<section id="three">
<h2>7. Check 3: the lone “3”</h2>
<div class="cols"><div>
<p>The second glyph of line 2 is a plain 3, and it occurs nowhere else. Every letter in the plaintext already has a glyph of its own,
so in a simple substitution the 3 must be one of B D F H J K M Q W X Y Z, unless it is a second form of a known letter (P and S both have two).</p>
<ul class="notes">
<li><b>Shape:</b> the writer builds glyphs from pieces of letters: E = middle bar, L = bottom bar, I = dot, A = A minus a leg, R = R minus its leg, O = split O.
A 3 is exactly what is left of a <b>B</b> without its upright stroke.</li>
<li><b>Frequency:</b> among two-letter tokens “L + unused letter”, <code>LB</code> (the pound abbreviation) is by far the most common in the word list (table).</li>
<li><b>Not a minus sign:</b> the dash in front of the 3 sits 4.0 px above the rule, like an L. A minus sign would sit at mid height, like the E dashes, so “−3” does not fit.</li>
<li><b>Not S:</b> the 3 is a mirror image of the writer’s S (ε), but no reading with “LS” makes sense.</li>
</ul>
</div><div>
<table class="narrow"><tr><th>Token</th><th class="n">word-list count</th></tr>{trows}</table>
</div></div>
</section>

<section id="forms">
<h2>8. Check 4: two hands, or two styles?</h2>
<p>Line 1 has its own forms of P, S and U:</p>
<table class="narrow ft">
<tr><th>Letter</th><th>Line 1</th><th>Lines 2–3</th></tr>
<tr><td class="L">P</td><td>{sprite(by_letter['P'][0][3], 1.3)} ɸ in PASSPORT (×2)</td><td>{sprite(by_letter['P'][2][3], 1.3)} ρ in LEPTO, LAPTOP (×3)</td></tr>
<tr><td class="L">S</td><td>{sprite(by_letter['S'][0][3], 1.3)} tall ξ in PASSPORT (×2)</td><td>{sprite(by_letter['S'][3][3], 1.3)} ε in USA, LEVELS, INSURANCE</td></tr>
<tr><td class="L">U</td><td>{sprite(by_letter['U'][0][3], 1.3)} ⋏ with tick and crossbar</td><td>{sprite(by_letter['U'][1][3], 1.3)} plain ⋏</td></tr>
</table>
<p>The short ε also appears in line 1 (in USA), so the forms are not split cleanly by line. They look more like the same writer being more careful at the start, much as handwriting mixes capital and lowercase forms,
than like a homophonic system. The search in check 2 needs the two P forms to be the same letter.</p>
</section>

<section id="meaning">
<h2>9. What the three lines mean</h2>
<ul class="notes">
<li><b>PASSPORT USA</b>: apply for or renew a US passport. It reads naturally as a to-do item.</li>
<li><b>GET LAPTOP INSURANCE</b>: matches the plain-text item two lines below it, “Pay mazda insurance”.</li>
<li><b>LB LEPTO LEVELS</b>: the only unclear line. “Lepto” is the usual short name for leptospirosis.
Vets and doctors order “lepto” antibody titres, and lepto is part of the routine dog vaccine. So a reading like “lab: lepto levels” or “pound(s) / lepto levels” is possible, but that is guesswork.
In 2013 Dave also wondered if some other solution might fit this line. With the key forced by the other words, the letters LEPTO are now fixed, and only the first word is open.</li>
</ul>
<p class="note">The context (sactech’s blog was about his marriage, and the cipher was “used allot in my household”) suggests these were a family member’s private notes.
This page sticks to the cipher and does not try to identify the writer.</p>
</section>

<section id="tool">
<h2>10. Encoder / decoder</h2>
<div class="cols"><div>
<h3>Decode</h3>
<p class="small muted">Tokens separated by spaces, with <code>/</code> between words: <code>ɸ ⊦ ξ ξ ɸ () D * / ⋏ ε ⊦</code>.
You can also paste Dave’s 2013 ASCII transcription (<code>oteeo()d* yet</code> …) and pick that mode.</p>
<div class="ctl"><label><input type="radio" name="dm" value="tok" checked> glyph tokens</label>
<label><input type="radio" name="dm" value="ascii"> 2013 ASCII (o t e () d * y _ - p f r. j . T c 3)</label></div>
<textarea id="din" rows="4">{E(chr(10).join(tr_lines))}</textarea>
<div class="out" id="dout"></div>
</div><div>
<h3>Encode</h3>
<p class="small muted">Letters with no known glyph are shown as dashed boxes. B uses the tentative 3.</p>
<input type="text" id="ein" value="GET LAPTOP INSURANCE">
<div class="ctl"><label><input type="checkbox" id="phi"> use line-1 forms (ɸ, ξ, barred ⋏)</label></div>
<div class="encg" id="eg"></div>
<div class="out" id="eout"></div>
</div></div>
</section>

<section id="sources">
<h2>11. Sources and people</h2>
<ul class="ref">
<li><b>sactech</b>, Cipher Mysteries “About” page comment, 24 Feb 2013 8:52 pm: <a href="https://ciphermysteries.com/about#comment-199595">ciphermysteries.com/about#comment-199595</a>,
linking his blog post <a href="https://web.archive.org/web/20130305002025/http://jefferyjohnson.net/crack-this-cipher/">“crack this cipher”</a>
(jefferyjohnson.net, 24 Feb 2013, archived 5 Mar 2013; the site is now gone) and the scan <code>decrypt.jpg</code>. The archived post has no comments, and no follow-up post was archived.</li>
<li><b>Dave Oranchak</b> (“Dave”), reply of 25 Feb 2013 1:30 pm: <a href="https://ciphermysteries.com/about#comment-199863">comment-199863</a>, with the key page
<a href="https://zodiackillerciphers.com/images/sactech/">zodiackillerciphers.com/images/sactech/</a> (its 16 glyph crops are kept in <code>img/key2013/</code>),
and his Evernote note “sactech cipher” (created 25 Feb 2013), which keeps the ASCII transcription and the trial readings (“passport laptop levels”, “passport manton museums” …).</li>
<li><b>Nick Pelling</b>, blog host, 25 Feb 2013 1:32 pm: “What Dave said.” (<a href="https://ciphermysteries.com/about#comment-199864">comment-199864</a>).</li>
<li><b>bdid1dr</b>, 2 Oct 2013 6:25 pm (<a href="https://ciphermysteries.com/about#comment-293146">comment-293146</a>): suggested adding a K to get “KLEPTO”, i.e. kleptomaniac levels (rejected above).</li>
<li>sactech never replied, so the plaintext has never been confirmed by the household.</li>
</ul>
</section>

<section id="files">
<h2>12. Files</h2>
<ul class="ref small">
<li><a href="img/decrypt.jpg">img/decrypt.jpg</a>: the scan (MD5 957de350…, identical to the zodiackillerciphers.com copy and the Evernote attachment).</li>
<li><a href="transcription.txt">transcription.txt</a>: glyph tokens, key, plaintext, and the 2013 ASCII transcription.</li>
<li><a href="work/reading_data.py">work/reading_data.py</a>: glyph boxes and readings. <a href="work/measure_dashes.py">work/measure_dashes.py</a> → <a href="work/dashes.json">dashes.json</a>.</li>
<li><a href="work/uniqueness.py">work/uniqueness.py</a> → <a href="work/uniqueness.json">uniqueness.json</a>; <a href="work/variant_check.py">work/variant_check.py</a> → <a href="work/variant_check.json">variant_check.json</a>.</li>
<li><a href="work/build_report.py">work/build_report.py</a>: builds this page and the transcription.</li>
</ul>
</section>
</main>
<footer>Re-checked 30 December 2026. Solution first published by Dave Oranchak on Cipher Mysteries, 25 February 2013.</footer>
<script>
const IMG={json.dumps(IMG)}, IMW={IMW}, IMH={IMH};
const T2L={json.dumps(TOK2LET, ensure_ascii=False)};
const BOX={json.dumps(enc_data, ensure_ascii=False)};
const ASC={{'o':'P','t':'A','e':'S','()':'O','d':'R','*':'T','y':'U','_':'L','-':'E','p':'P','f':'P','r.':'V','r':'V','j':'G','.':'I','T':'N','c':'C','3':'B'}};
// highlight
function hit(sel,on){{document.querySelectorAll(sel).forEach(e=>e.classList.toggle('hit',on));}}
document.querySelectorAll('tr[data-k]').forEach(tr=>{{
  const k=tr.dataset.k;
  tr.addEventListener('mouseenter',()=>hit('[data-l="'+k+'"]',true));
  tr.addEventListener('mouseleave',()=>hit('[data-l="'+k+'"]',false));
}});
document.querySelectorAll('[data-id]').forEach(el=>{{
  const id=el.dataset.id;
  el.addEventListener('mouseenter',()=>hit('[data-id="'+id+'"]',true));
  el.addEventListener('mouseleave',()=>hit('[data-id="'+id+'"]',false));
}});
document.getElementById('showall').addEventListener('change',e=>document.getElementById('stage').classList.toggle('show',e.target.checked));
// decoder
function decode(){{
  const mode=document.querySelector('input[name=dm]:checked').value;
  const lines=document.getElementById('din').value.split('\\n');
  const out=lines.map(line=>{{
    if(mode==='tok'){{
      return line.split('/').map(w=>w.trim().split(/\\s+/).filter(Boolean).map(t=>{{
        const l=T2L[t]; return l?(t==='3'?'b':l):'?';}}).join('')).join(' ');
    }}
    let r='',i=0;
    while(i<line.length){{
      const two=line.substr(i,2);
      if(ASC[two]){{r+=ASC[two];i+=2;continue;}}
      const ch=line[i];
      if(ch===' '){{if(!r.endsWith(' '))r+=' ';i++;continue;}}
      if(ch==='('||ch===')'){{ if(ch==='(')r+='O'; i++; continue;}}
      r+=ASC[ch]?(ch==='3'?'b':ASC[ch]):'?'; i++;
    }}
    return r.trim();
  }});
  document.getElementById('dout').textContent=out.join('\\n')+'\\n\\n(lowercase b = the tentative “3”; ? = unknown token)';
}}
document.getElementById('din').addEventListener('input',decode);
document.querySelectorAll('input[name=dm]').forEach(r=>r.addEventListener('change',decode));
// encoder
const L2T={{}}; for(const [t,l] of Object.entries(T2L)){{ if(!(l in L2T)) L2T[l]=t; }}
L2T['P']='ρ'; L2T['S']='ε'; L2T['U']='⋏';
function spr(box,s){{const [x0,y0,x1,y1]=box;const d=document.createElement('span');d.className='g';
  d.style.cssText=`width:${{(x1-x0)*s}}px;height:${{(y1-y0)*s}}px;background-image:url(${{IMG}});background-size:${{IMW*s}}px ${{IMH*s}}px;background-position:-${{x0*s}}px -${{y0*s}}px;margin:0 1px`;return d;}}
function encode(){{
  const fancy=document.getElementById('phi').checked;
  const txt=document.getElementById('ein').value.toUpperCase();
  const eg=document.getElementById('eg'); eg.innerHTML=''; const toks=[];
  for(const w of txt.split(/\\s+/).filter(Boolean)){{
    if(toks.length){{toks.push('/'); const g=document.createElement('span'); g.className='wgap'; eg.appendChild(g);}}
    for(const ch of w){{
      if(!/[A-Z]/.test(ch)) continue;
      let t=L2T[ch];
      if(fancy&&ch==='P') t='ɸ'; if(fancy&&ch==='S') t='ξ';
      if(t){{ let box=BOX[t]; if(fancy&&ch==='U') box={json.dumps(list(by_letter['U'][0][3]))}; eg.appendChild(spr(box,1.3)); toks.push(t); }}
      else {{ const p=document.createElement('span'); p.className='ph'; p.textContent=ch.toLowerCase(); eg.appendChild(p); toks.push('['+ch+']'); }}
    }}
  }}
  document.getElementById('eout').textContent=toks.join(' ');
}}
document.getElementById('ein').addEventListener('input',encode);
document.getElementById('phi').addEventListener('change',encode);
decode(); encode();
</script>
</body>
</html>
'''
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html,', total, 'glyphs;', 'transcription.txt')
