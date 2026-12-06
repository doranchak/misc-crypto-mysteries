"""Build index.html (solution report) + glyph crops for the jackwhitch cipher.
Run: /opt/homebrew/bin/python3.11 build_solution.py
Inputs: cipher.jpg, glyphs.json (line-slot transcription; two readings corrected below).
"""
import os, json, html
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, 'glyphs.json')))
im = cv2.imread(os.path.join(HERE, 'cipher.jpg'))
os.makedirs(os.path.join(HERE, 'img', 'g'), exist_ok=True)

# ---------------- the rule ----------------
L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
STEM = {(0, 0): 0, (1, 1): 1, (1, 0): 2, (0, 1): 3}     # (upper stem, lower stem) -> digit
def value(f):
    UL, UR, cu, LL, LR, cl = f
    return UL + 4 * UR + 16 * LL + 64 * (LR + 4 * STEM[(cu, cl)])
def meaning(N):
    if N < 676: return L[N // 26] + L[N % 26]
    if 679 <= N < 705: return L[N - 679]
    if 715 <= N < 741: return '␣' + L[N - 715]
    if 744 <= N < 770: return L[N - 744] + '␣'
    return {771: '.', 772: ',', 796: ':', 801: "'"}.get(N, '?')     # 801 only in the second message (YOU'RE)

# readings fixed after re-checking the photo (old transcription missed one arm in each)
CORR = {39: [3, 0, 0, 2, 3, 0], 61: [0, 2, 1, 0, 0, 1]}
# writer's slips: glyph -> (intended pair, note)
SLIP = {9: ('YP', 'drawn as YS (one arm differs)'),
        54: ('ON', 'one stem line missing (OP pointed this out in the thread)'),
        60: ('TA', 'stem line missing, so it reads JE'),
        81: ('S', 'should be the lone-S glyph, as in glyph 51; drawn differently')}
F = [CORR.get(g['n'], g['fields']) for g in G]
vals = [value(f) for f in F]
decoded = [meaning(v) for v in vals]
intended = [SLIP[g['n']][0] if g['n'] in SLIP else d for g, d in zip(G, decoded)]
plain = ''.join(intended).replace('␣', ' ')
n_ok = sum(1 for g in G if g['n'] not in SLIP)

# ---------------- second message: r/Cipher 1sg2794 (cipher2.jpg) ----------------
# Same rule, drawn half a line lower: both hubs sit ON ruled lines and the stems meet mid-band.
# (upper hub x, y), (lower hub x, y) in cipher2.jpg pixels, fields [UL, UR, cu, LL, LR, cl]. Read by hand and
# checked by drawing the reading back over the photo (img/cipher2_read.jpg). Rows: glyphs 1-24, 25-29.
G2 = [((297, 147), (297, 270), [3, 3, 0, 1, 1, 0]), ((440, 142), (455, 268), [0, 2, 0, 2, 1, 0]), ((590, 145), (605, 262), [0, 1, 1, 3, 3, 0]),
      ((722, 142), (722, 262), [2, 1, 1, 2, 0, 1]), ((820, 140), (820, 260), [0, 2, 1, 0, 0, 1]), ((932, 137), (945, 257), [3, 0, 1, 2, 3, 0]),
      ((1045, 137), (1047, 257), [0, 0, 1, 0, 2, 1]), ((1172, 132), (1182, 255), [1, 0, 0, 2, 0, 1]), ((1317, 132), (1317, 245), [2, 3, 1, 3, 2, 1]),
      ((1422, 127), (1435, 245), [1, 0, 1, 1, 3, 0]), ((1537, 122), (1535, 240), [1, 2, 1, 3, 1, 1]), ((1655, 122), (1655, 237), [2, 0, 1, 1, 1, 1]),
      ((1752, 117), (1747, 232), [2, 1, 1, 1, 3, 0]), ((1835, 120), (1845, 232), [1, 1, 0, 2, 3, 0]), ((1935, 117), (1940, 227), [0, 3, 1, 2, 3, 0]),
      ((2030, 107), (2042, 227), [2, 1, 1, 2, 0, 1]), ((2112, 107), (2115, 225), [0, 2, 1, 0, 0, 1]), ((2227, 102), (2250, 225), [3, 0, 1, 2, 3, 0]),
      ((2335, 102), (2337, 215), [0, 0, 1, 0, 2, 1]), ((2450, 97), (2465, 212), [1, 0, 0, 2, 0, 1]), ((2570, 90), (2580, 207), [2, 3, 1, 3, 2, 1]),
      ((2680, 90), (2697, 202), [1, 0, 1, 1, 3, 0]), ((2795, 87), (2805, 200), [1, 2, 1, 3, 1, 1]), ((2915, 87), (2915, 200), [2, 0, 1, 1, 1, 1]),
      ((285, 400), (287, 515), [2, 3, 1, 0, 3, 0]), ((395, 395), (400, 520), [0, 1, 0, 1, 3, 0]), ((515, 392), (520, 520), [2, 3, 1, 1, 3, 0]),
      ((625, 390), (625, 515), [3, 3, 1, 2, 1, 1]), ((710, 382), (712, 512), [0, 2, 0, 1, 0, 0])]
G2_ROWS = [24, 5]
vals2 = [value(f) for _, _, f in G2]
dec2 = [meaning(v) for v in vals2]
plain2 = ''.join(dec2).replace('␣', ' ')
assert '?' not in dec2

# ---------------- glyph drawings (SVG) ----------------
SLOT = {'U1': ((-1, 0), (0, 1)), 'U2': ((1, 0), (0, 1)), 'U3': ((-1, 1), (0, 1)), 'U4': ((1, 1), (0, 1)), 'U5': ((-1, 2), (0, 1)),
        'U6': ((0, 2), (0, 1)), 'U7': ((1, 2), (0, 1)), 'L1': ((-1, 2), (0, 3)), 'L2': ((0, 2), (0, 3)), 'L3': ((1, 2), (0, 3)),
        'L4': ((-1, 3), (0, 3)), 'L5': ((1, 3), (0, 3)), 'L6': ((-1, 4), (0, 3)), 'L7': ((1, 4), (0, 3))}
ARM = {'UL': {1: 'U1', 2: 'U3', 3: 'U5'}, 'UR': {1: 'U2', 2: 'U4', 3: 'U7'}, 'LL': {1: 'L6', 2: 'L4', 3: 'L1'}, 'LR': {1: 'L7', 2: 'L5', 3: 'L3'}}
def segs(f):
    UL, UR, cu, LL, LR, cl = f
    s = [ARM[k][v] for k, v in (('UL', UL), ('UR', UR), ('LL', LL), ('LR', LR)) if v]
    return s + (['U6'] if cu else []) + (['L2'] if cl else [])
def svg(sg, w=30, guide=True, hl=()):
    X = lambda x: 50 + x * 36; Y = lambda l: 10 + l * 45
    o = f'<svg width="{w}" height="{w * 2}" viewBox="0 0 100 200" class="gsvg">'
    if guide:
        o += f'<line x1="0" y1="{Y(2)}" x2="100" y2="{Y(2)}" stroke="#9cc3dd" stroke-width="3"/>'
        for k, (a, b) in SLOT.items():
            o += f'<line x1="{X(a[0])}" y1="{Y(a[1])}" x2="{X(b[0])}" y2="{Y(b[1])}" stroke="#e4e0d6" stroke-width="5"/>'
    for k in sg:
        (a, b) = SLOT[k]; c = '#c2410c' if k in hl else 'currentColor'
        o += f'<line x1="{X(a[0])}" y1="{Y(a[1])}" x2="{X(b[0])}" y2="{Y(b[1])}" stroke="{c}" stroke-width="8" stroke-linecap="round"/>'
    return o + '</svg>'

# ---------------- crops from the photo ----------------
S, OX, OY = 1.36, 150, 520      # glyphs.json coordinates -> cipher.jpg pixels
for g in G:
    C, y2, uy = g['C'], g['y2'], g['uy']
    x0, x1 = (C - 100) * S + OX, (C + 100) * S + OX
    y0, y1 = (y2 - 2 * uy - 25) * S + OY, (y2 + 2 * uy + 25) * S + OY
    a = im[int(max(0, y0)):int(y1), int(max(0, x0)):int(x1)]
    a = cv2.resize(a, (int(a.shape[1] * 110 / a.shape[0]), 110), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(HERE, 'img', 'g', f'{g["n"]:03d}.jpg'), a, [cv2.IMWRITE_JPEG_QUALITY, 84])
small = cv2.resize(im, (1000, int(im.shape[0] * 1000 / im.shape[1])), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(HERE, 'img', 'cipher_small.jpg'), small, [cv2.IMWRITE_JPEG_QUALITY, 84])

# second message: crops + the reading drawn back over the photo
im2 = cv2.imread(os.path.join(HERE, 'cipher2.jpg'))
os.makedirs(os.path.join(HERE, 'img', 'g2'), exist_ok=True)
for i, ((ux, uy), (lx, ly), f) in enumerate(G2):
    a = im2[max(0, min(uy, ly) - 80):max(uy, ly) + 80, max(0, min(ux, lx) - 78):max(ux, lx) + 78]
    a = cv2.resize(a, (int(a.shape[1] * 110 / a.shape[0]), 110), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(HERE, 'img', 'g2', f'{i + 1:03d}.jpg'), a, [cv2.IMWRITE_JPEG_QUALITY, 84])
from PIL import Image, ImageDraw, ImageFont
ov = Image.open(os.path.join(HERE, 'cipher2.jpg')).convert('RGB')
dr = ImageDraw.Draw(ov, 'RGBA')
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 30)
DX, DY = 68, 58                     # one arm: horizontal reach, and half the ruled-line spacing
for i, ((ux, uy), (lx, ly), f) in enumerate(G2):
    UL, UR, cu, LL, LR, cl = f
    col = (214, 40, 40, 150) if i % 2 == 0 else (30, 90, 230, 150)
    def arm(hx, hy, side, v, up):
        if v:
            sy = -1 if up else 1
            dr.line([(hx, hy), (hx + side * DX, {1: hy + sy * DY, 2: hy, 3: hy - sy * DY}[v])], fill=col, width=9)
    arm(ux, uy, -1, UL, True); arm(ux, uy, 1, UR, True); arm(lx, ly, -1, LL, False); arm(lx, ly, 1, LR, False)
    if cu: dr.line([(ux, uy), (ux, uy + DY)], fill=col, width=9)
    if cl: dr.line([(lx, ly), (lx, ly - DY)], fill=col, width=9)
    ty = max(2, uy - 95) if i < G2_ROWS[0] else ly + 62
    dr.text((ux, ty), str(i + 1), fill=(20, 110, 40, 255), font=font, anchor='mt')
ov = ov.resize((1600, int(ov.height * 1600 / ov.width)), Image.LANCZOS)
ov.save(os.path.join(HERE, 'img', 'cipher2_read.jpg'), quality=85)

# ---------------- page pieces ----------------
def cell(g, f, v, d):
    n = g['n']; cls = 'slip' if n in SLIP else ('corr' if n in CORR else '')
    lab = SLIP[n][0] if n in SLIP else d
    title = f'glyph {n}: value {v}' + (f' (drawn = {d}; {SLIP[n][1]})' if n in SLIP else '') + (' (reading corrected)' if n in CORR else '')
    return (f'<figure class="gc {cls}" title="{html.escape(title)}"><img src="img/g/{n:03d}.jpg" alt="glyph {n}" loading="lazy">'
            f'<div class="dg">{svg(segs(f), 22, guide=False)}</div><figcaption><b>{html.escape(lab)}</b><span>{v}</span></figcaption></figure>')
rows_html = ''
for r in sorted({g['row'] for g in G}):
    gs = [(g, f, v, d) for g, f, v, d in zip(G, F, vals, decoded) if g['row'] == r]
    rows_html += f'<div class="row"><span class="rn">{r}</span>' + ''.join(cell(*x) for x in gs) + '</div>'
def cell2(i, f, v, d):
    new = v == 801
    title = f'glyph {i}: value {v}' + (' (value not used in the first message)' if new else '')
    return (f'<figure class="gc{" corr" if new else ""}" title="{html.escape(title)}"><img src="img/g2/{i:03d}.jpg" alt="glyph {i}" loading="lazy">'
            f'<div class="dg">{svg(segs(f), 22, guide=False)}</div><figcaption><b>{html.escape(d)}</b><span>{v}</span></figcaption></figure>')
rows2_html, k = '', 0
for r, cnt in enumerate(G2_ROWS, 1):
    rows2_html += f'<div class="row"><span class="rn">{r}</span>' + ''.join(
        cell2(i + 1, G2[i][2], vals2[i], dec2[i]) for i in range(k, k + cnt)) + '</div>'
    k += cnt
plain2_lines = html.escape(plain2).replace(' LIVE ', ' LIVE<br>', 1)

# Likely intended text: the full saying, of which the drawing is a copy with one run of glyphs skipped.
PUNCT_N = {'.': 771, ',': 772, ':': 796, "'": 801}
def encode(t):                       # same greedy pairing as the page's encoder
    out, i = [], 0
    while i < len(t):
        a, b = t[i], (t[i + 1] if i + 1 < len(t) else None)
        if a in PUNCT_N: out.append(PUNCT_N[a]); i += 1
        elif a == ' ': out.append(715 + L.index(b)); i += 2
        elif b and b in L: out.append(26 * L.index(a) + L.index(b)); i += 2
        elif b == ' ': out.append(744 + L.index(a)); i += 2
        else: out.append(679 + L.index(a)); i += 1
    return out
def fields_of(N):
    s = N >> 8; cu, cl = next(k for k, d in STEM.items() if d == s)
    return [N % 4, (N >> 2) % 4, cu, (N >> 4) % 4, (N >> 6) % 4, cl]
INTENDED2 = "DREAM LIKE YOU'RE GONNA LIVE FOREVER, LIVE LIKE YOU'RE GONNA DIE TODAY"
full2 = encode(INTENDED2)
SKIP = len(full2) - len(vals2)
skip_starts = [k for k in range(len(full2) - SKIP + 1) if full2[:k] + full2[k + SKIP:] == vals2]
assert skip_starts, 'drawing is not the intended text minus one run'
SK0 = skip_starts[-1]                # mark FO RE VE R , ␣L IV E␣ (any of the equivalent positions fits)
def fit(mid):                        # does "DREAM ... {mid} LIKE ..." minus one run give the drawing?
    f = encode(f"DREAM LIKE YOU'RE GONNA {mid} LIKE YOU'RE GONNA DIE TODAY"); k = len(f) - len(vals2)
    return k > 0 and any(f[:j] + f[j + k:] == vals2 for j in range(len(f) - k + 1))
assert fit('LIVE FOREVER. LIVE') and fit('LIVE FOREVER: LIVE') and not fit('LIVE FOREVER LIVE') and not fit('LIVE FOREVER,LIVE')
skip_cards = ''.join(
    f'<figure class="gc{" slip" if SK0 <= j < SK0 + SKIP else ""}" title="glyph {j + 1} of the full saying: value {N}'
    f'{" (not in the drawing)" if SK0 <= j < SK0 + SKIP else ""}"><div class="dg">{svg(segs(fields_of(N)), 22, guide=False)}</div>'
    f'<figcaption><b>{html.escape(meaning(N))}</b><span>{N}</span></figcaption></figure>' for j, N in enumerate(full2))
intended2_lines = html.escape(INTENDED2).replace(', ', ',<br>')

arm_demo = ''
for name, lab in (('UL', 'upper left'), ('UR', 'upper right'), ('LL', 'lower left'), ('LR', 'lower right')):
    cells = ''.join(f'<td>{svg([ARM[name][v]] if v else [], 34, hl=[ARM[name][v]] if v else [])}<div class="mono">{v}</div></td>' for v in range(4))
    arm_demo += f'<tr><th>{lab} arm</th>{cells}</tr>'
stem_demo = ''.join(f'<td>{svg((["U6"] if cu else []) + (["L2"] if cl else []), 34, hl=["U6", "L2"])}<div class="mono">{d}</div></td>'
                    for (cu, cl), d in sorted(STEM.items(), key=lambda x: x[1]))
ex = G[0]; exf = F[0]
UL, UR, cu, LL, LR, cl = exf
example = (f'{svg(segs(exf), 44, hl=segs(exf))}<p class="mono">UL={UL}, UR={UR}, LL={LL}, LR={LR}, stems = both → s=1<br>'
           f'N = {UL} + 4·{UR} + 16·{LL} + 64·({LR} + 4·1) = {value(exf)} = 26·{value(exf)//26} + {value(exf)%26} → '
           f'{L[value(exf)//26]}{L[value(exf)%26]}</p>')
slip_rows = ''.join(f'<tr><td class="n">{n}</td><td class="mono">{meaning(value(F[n-1])) if meaning(value(F[n-1]))!="?" else "(no meaning)"} = {value(F[n-1])}</td><td class="mono">{t}</td><td>{html.escape(note)}</td></tr>'
                    for n, (t, note) in sorted(SLIP.items()))
plain_lines = plain.replace(':', ':<br>').replace(', ', ',<br>')

# ---------------- encode / decode tool (plain strings: no f-string brace doubling) ----------------
TOOL_CFG = json.dumps({'slot': SLOT, 'arm': ARM, 'stem': {f'{cu}{cl}': d for (cu, cl), d in STEM.items()},
                       'cipher': vals, 'cipher2': vals2, 'rows': [sum(1 for g in G if g['row'] == r) for r in sorted({g['row'] for g in G})]},
                      separators=(',', ':'))
TOOL_CSS = r'''
.tool{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}
.tool h3{font-size:16px;margin:0 0 6px}
.tool textarea{width:100%;font:15px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}
.tool button{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:6px 6px 0 0}
.tool button:hover{border-color:var(--accent)} .tool button.primary{background:var(--accent);border-color:var(--accent);color:var(--bg)}
.tool label.opt{font-size:13px;color:var(--muted);margin-right:12px;white-space:nowrap}
.tool .note{font-size:13px;color:var(--warn);min-height:1em;margin:6px 0 0}
.tool .out{font:600 17px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:10px 0 4px;white-space:pre-wrap;word-break:break-word;min-height:2.2em}
.tool .nums{font:13px/1.5 var(--mono);color:var(--muted);word-break:break-word;margin:4px 0}
.strip{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.tg{width:52px;text-align:center;background:var(--soft);border:1px solid transparent;border-radius:6px;padding:4px 2px 3px;cursor:pointer}
.tg:hover{border-color:var(--accent)} .tg svg{display:block;margin:0 auto}
.tg b{display:block;font:700 14px var(--mono);color:var(--good)} .tg span{display:block;font:11px var(--mono);color:var(--muted)}
.tg.bad{background:var(--warn-soft);border-color:var(--warn)} .tg.bad b{color:var(--warn)}
.tg.sel{border-color:var(--blue);background:var(--blue-soft)}
.tsvg .ruled{stroke:#9cc3dd} .tsvg .guide{stroke:var(--line)} .tsvg .ink{stroke:currentColor} .tsvg{color:var(--ink)}
.builder{display:grid;grid-template-columns:auto minmax(0,1fr);gap:22px;align-items:start}
@media (max-width:640px){.builder{grid-template-columns:1fr}}
.bsvg .hit{stroke:transparent;stroke-width:22;cursor:pointer} .bsvg .hit:hover+.vis{stroke:var(--accent);opacity:.55}
.bsvg .vis{stroke:var(--line);stroke-width:7;stroke-linecap:round;pointer-events:none} .bsvg .vis.on{stroke:currentColor;opacity:1}
.bsvg .ruled{stroke:#9cc3dd;stroke-width:3} .bsvg{color:var(--ink)}
.digits{border-collapse:collapse;font-size:13.5px} .digits th{background:none;color:var(--muted);font-weight:600;padding:3px 8px 3px 0;border:0;text-align:left}
.digits td{padding:3px 0;border:0} .seg{display:inline-flex;border:1px solid var(--line);border-radius:6px;overflow:hidden}
.seg input{position:absolute;opacity:0;pointer-events:none} .seg label{font:600 13px var(--mono);padding:3px 9px;cursor:pointer;border-left:1px solid var(--line);background:var(--bg)}
.seg label:first-of-type{border-left:0} .seg input:checked+label{background:var(--accent);color:var(--bg)} .seg input:focus-visible+label{outline:2px solid var(--blue)}
.readout{font:600 15px var(--mono);margin:10px 0 2px} .readout .big{font-size:26px;color:var(--good)} .readout .big.bad{color:var(--warn)}
'''
TOOL_HTML = r'''
<section id="tool">
<h2>Encode and decode</h2>
<p>This tool applies the rule above in both directions. The encoder splits text into glyph tokens the same way the writer did: it reads left to right
and takes two characters at a time. A letter goes alone only when punctuation or the end of the text follows it. A space before
punctuation is dropped, because no glyph holds one. Run on the plaintext above, it gives
the writer's 118 glyphs, with the four slips corrected.</p>

<div class="tool">
<h3>Encode text</h3>
<textarea id="encIn" rows="3" spellcheck="false" aria-label="Text to encode">There are many types of monsters that scare me.</textarea>
<div>
<label class="opt"><input type="checkbox" id="encGuides"> show empty line slots</label>
<button id="encToDec">Send numbers to the decoder</button>
<button id="encSvg">Download as SVG</button>
</div>
<p class="note" id="encNote"></p>
<div class="nums" id="encNums"></div>
<div class="strip" id="encStrip"></div>
</div>

<div class="tool">
<h3>Decode</h3>
<div class="builder">
<div><svg id="bsvg" class="bsvg" width="150" height="300" viewBox="0 0 100 200" role="group" aria-label="Glyph builder: click a line to draw it"></svg></div>
<div>
<p class="small muted" style="margin-top:0">Draw a glyph by clicking its lines, or set the digits below. Clicking a second line on the same arm moves the arm there.</p>
<table class="digits" id="bdigits"></table>
<div class="readout">N = <span id="bN">0</span> → <span class="big" id="bMean">AA</span></div>
<button class="primary" id="bAdd">Add glyph to message</button><button id="bClear">Clear glyph</button>
</div>
</div>
<p style="margin-top:16px">Message, as glyph values N (separate them with spaces or commas):</p>
<textarea id="decIn" rows="2" spellcheck="false" aria-label="Glyph values to decode"></textarea>
<div>
<button id="decRow1">Load cipher row 1</button><button id="decAll">Load the whole cipher (118 glyphs as drawn)</button><button id="decTwo">Load the second message (29 glyphs)</button>
<button id="decBack">Remove last glyph</button><button id="decClear">Clear</button>
</div>
<p class="note" id="decNote"></p>
<div class="out" id="decOut"></div>
<div class="strip" id="decStrip"></div>
<p class="small muted">Click a glyph in this strip to load it into the builder. A value with no known meaning shows as <b>?</b>. Those include
676–678, 705–714, 797–800 and everything from 802 up. The writer used none of them, so the tool doesn't guess what they mean. Two meanings
come from context alone: the colon (796) appears once in the first cipher, and the apostrophe (801) appears only in YOU'RE in the second message.
Loading the whole cipher shows the four slips as drawn: __SLIPS__.</p>
</div>
</section>
'''
_sl = [f'glyph {n} reads {meaning(value(F[n - 1]))} (for {t})' for n, (t, _) in sorted(SLIP.items())]
TOOL_HTML = TOOL_HTML.replace('__SLIPS__', ', '.join(_sl[:-1]) + ' and ' + _sl[-1])
TOOL_JS = r'''
<script>
(function () {
const C = __CFG__;
const L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', SP = '␣';
const ARMS = ['UL', 'UR', 'LL', 'LR'];
const STEMS = [[0, 0], [1, 1], [1, 0], [0, 1]];           // s -> [upper stem, lower stem]
const PUNCT = { '.': 771, ',': 772, ':': 796, "'": 801 };
const $ = id => document.getElementById(id);
const X = x => 50 + x * 36, Y = l => 10 + l * 45;

// ---- the rule ----
function meaning(N) {
  if (N >= 0 && N < 676) return L[Math.floor(N / 26)] + L[N % 26];
  if (N >= 679 && N < 705) return L[N - 679];
  if (N >= 715 && N < 741) return SP + L[N - 715];
  if (N >= 744 && N < 770) return L[N - 744] + SP;
  for (const k in PUNCT) if (PUNCT[k] === N) return k;
  return null;
}
function fields(N) {        // N -> {UL, UR, LL, LR, s, cu, cl}
  const f = { UL: N % 4, UR: (N >> 2) % 4, LL: (N >> 4) % 4, LR: (N >> 6) % 4, s: N >> 8 };
  [f.cu, f.cl] = STEMS[f.s];
  return f;
}
const value = f => f.UL + 4 * f.UR + 16 * f.LL + 64 * (f.LR + 4 * f.s);
function segs(f) {
  const s = ARMS.filter(a => f[a]).map(a => C.arm[a][f[a]]);
  if (f.cu) s.push('U6'); if (f.cl) s.push('L2');
  return s;
}
// text -> tokens, greedy left to right, as the writer split it
function tokenize(text) {
  const dropped = new Set();
  let t = '';
  for (const ch of text.toUpperCase().replace(/\s+/g, ' ').replace(/[‘’`]/g, "'")) {
    if (L.includes(ch) || ch === ' ' || ch in PUNCT) t += ch; else dropped.add(ch);
  }
  t = t.replace(/ +/g, ' ').replace(/ (?=[.,:'])/g, '').trim();
  const out = [];
  for (let i = 0; i < t.length;) {
    const a = t[i], b = t[i + 1];
    if (a in PUNCT) { out.push([a, PUNCT[a]]); i += 1; }
    else if (a === ' ') { out.push([SP + b, 715 + L.indexOf(b)]); i += 2; }   // b is always a letter here
    else if (b !== undefined && L.includes(b)) { out.push([a + b, 26 * L.indexOf(a) + L.indexOf(b)]); i += 2; }
    else if (b === ' ') { out.push([a + SP, 744 + L.indexOf(a)]); i += 2; }
    else { out.push([a, 679 + L.indexOf(a)]); i += 1; }
  }
  return { tokens: out, dropped: [...dropped] };
}

// ---- drawing ----
function glyphSVG(N, w, guides) {
  const on = new Set(segs(fields(N)));
  let o = `<svg class="tsvg" width="${w}" height="${2 * w}" viewBox="0 0 100 200" aria-hidden="true">`;
  o += `<line class="ruled" x1="0" y1="${Y(2)}" x2="100" y2="${Y(2)}" stroke-width="3"/>`;
  for (const k in C.slot) {
    const [[ax, ay], [bx, by]] = C.slot[k];
    if (on.has(k)) o += `<line class="ink" x1="${X(ax)}" y1="${Y(ay)}" x2="${X(bx)}" y2="${Y(by)}" stroke-width="9" stroke-linecap="round"/>`;
    else if (guides) o += `<line class="guide" x1="${X(ax)}" y1="${Y(ay)}" x2="${X(bx)}" y2="${Y(by)}" stroke-width="5"/>`;
  }
  return o + '</svg>';
}
function card(N, label, idx, bad) {
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  return `<div class="tg${bad ? ' bad' : ''}" data-n="${N}" data-i="${idx}" title="glyph ${idx + 1}: N = ${N}">` +
         `${glyphSVG(N, 26, $('encGuides').checked)}<b>${esc(label)}</b><span>${N}</span></div>`;
}

// ---- encoder ----
let lastTokens = [];
function encode() {
  const { tokens, dropped } = tokenize($('encIn').value);
  lastTokens = tokens;
  $('encStrip').innerHTML = tokens.map(([tok, N], i) => card(N, tok, i, false)).join('');
  $('encNums').textContent = tokens.length ? `${tokens.length} glyphs: ` + tokens.map(t => t[1]).join(' ') : '';
  $('encNote').textContent = dropped.length ? 'Not in the system, left out: ' + dropped.join(' ')
    + '  (glyphs exist only for A–Z, space, full stop, comma, colon and apostrophe)' : '';
}
function pageSVG(tokens) {      // the message on ruled lines, 16 glyphs a row like the original
  const per = 16, gw = 64, gh = 128, pad = 24, rows = Math.ceil(tokens.length / per);
  const W = pad * 2 + per * gw, H = pad * 2 + rows * (gh + 30);
  let o = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">` +
          `<rect width="100%" height="100%" fill="#fffef8"/>`;
  for (let r = 0; r < rows; r++) {
    const y0 = pad + r * (gh + 30), yl = y0 + gh / 2;
    o += `<line x1="0" y1="${yl}" x2="${W}" y2="${yl}" stroke="#9cc3dd" stroke-width="2"/>`;
    tokens.slice(r * per, (r + 1) * per).forEach(([tok, N], i) => {
      const x0 = pad + i * gw, sx = gw * 0.62 / 100, sy = gh / 200;
      for (const k of segs(fields(N))) {
        const [[ax, ay], [bx, by]] = C.slot[k];
        o += `<line x1="${(x0 + gw * 0.19 + X(ax) * sx).toFixed(1)}" y1="${(y0 + Y(ay) * sy).toFixed(1)}" ` +
             `x2="${(x0 + gw * 0.19 + X(bx) * sx).toFixed(1)}" y2="${(y0 + Y(by) * sy).toFixed(1)}" stroke="#1f2328" stroke-width="3.2" stroke-linecap="round"/>`;
      }
    });
  }
  return o + '</svg>';
}
function downloadSVG() {
  if (!lastTokens.length) return;
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([pageSVG(lastTokens)], { type: 'image/svg+xml' }));
  a.download = 'jackwhitch-glyphs.svg'; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// ---- decoder ----
function parseNums() {
  const parts = $('decIn').value.split(/[\s,;]+/).filter(Boolean);
  const nums = [], bad = [];
  for (const p of parts) {
    const n = /^\d+$/.test(p) ? parseInt(p, 10) : NaN;
    if (Number.isInteger(n) && n < 1024) nums.push(n); else bad.push(p);
  }
  return { nums, bad };
}
function decode() {
  const { nums, bad } = parseNums();
  const ms = nums.map(meaning);
  $('decOut').textContent = ms.map(m => m === null ? '?' : m.replace(SP, ' ')).join('');
  $('decStrip').innerHTML = nums.map((N, i) => card(N, ms[i] === null ? '?' : ms[i], i, ms[i] === null)).join('');
  const unk = ms.filter(m => m === null).length;
  $('decNote').textContent = (bad.length ? 'Ignored (not a whole number from 0 to 1023): ' + bad.join(' ') + '. ' : '') +
                             (unk ? `${unk} glyph${unk > 1 ? 's have values' : ' has a value'} with no known meaning.` : '');
}
const setNums = a => { $('decIn').value = a.join(' '); decode(); };

// ---- builder ----
let cur = { UL: 0, UR: 0, LL: 0, LR: 0, s: 0, cu: 0, cl: 0 };
const ARMNAME = { UL: 'upper left', UR: 'upper right', LL: 'lower left', LR: 'lower right' };
const ARMVAL = ['none', 'outward', 'horizontal', 'inward'];
function buildControls() {
  let h = '';
  for (const a of ARMS) {
    h += `<tr><th>${ARMNAME[a]} arm</th><td><span class="seg" role="radiogroup" aria-label="${ARMNAME[a]} arm">`;
    for (let v = 0; v < 4; v++) h += `<input type="radio" name="b${a}" id="b${a}${v}" value="${v}"><label for="b${a}${v}" title="${ARMVAL[v]}">${v}</label>`;
    h += `</span> <span class="small muted" id="b${a}t"></span></td></tr>`;
  }
  h += `<tr><th>stems (s)</th><td><span class="seg" role="radiogroup" aria-label="stems">`;
  ['none', 'both', 'upper', 'lower'].forEach((t, v) => { h += `<input type="radio" name="bs" id="bs${v}" value="${v}"><label for="bs${v}" title="${t}">${v}</label>`; });
  h += `</span> <span class="small muted" id="bst"></span></td></tr>`;
  $('bdigits').innerHTML = h;
  for (const a of [...ARMS, 's']) for (let v = 0; v < 4; v++)
    $(`b${a}${v}`).addEventListener('change', () => { cur[a] = v; if (a === 's') [cur.cu, cur.cl] = STEMS[v]; renderBuilder(); });
  let g = `<line class="ruled" x1="0" y1="${Y(2)}" x2="100" y2="${Y(2)}"/>`;
  for (const k in C.slot) {
    const [[ax, ay], [bx, by]] = C.slot[k], c = `x1="${X(ax)}" y1="${Y(ay)}" x2="${X(bx)}" y2="${Y(by)}"`;
    g += `<line class="hit" data-k="${k}" ${c}><title>${k}</title></line><line class="vis" id="v${k}" ${c}/>`;
  }
  $('bsvg').innerHTML = g;
  $('bsvg').querySelectorAll('.hit').forEach(el => el.addEventListener('click', () => toggle(el.dataset.k)));
}
function toggle(k) {
  if (k === 'U6' || k === 'L2') {
    if (k === 'U6') cur.cu ^= 1; else cur.cl ^= 1;
    cur.s = STEMS.findIndex(([u, l]) => u === cur.cu && l === cur.cl);
  } else {
    for (const a of ARMS) for (const v of [1, 2, 3]) if (C.arm[a][v] === k) cur[a] = cur[a] === v ? 0 : v;
  }
  renderBuilder();
}
function loadBuilder(N) { cur = fields(N); renderBuilder(); }
function renderBuilder() {
  const on = new Set(segs(cur));
  for (const k in C.slot) $('v' + k).classList.toggle('on', on.has(k));
  for (const a of ARMS) { $(`b${a}${cur[a]}`).checked = true; $(`b${a}t`).textContent = ARMVAL[cur[a]]; }
  $(`bs${cur.s}`).checked = true; $('bst').textContent = ['no stems', 'both stems', 'upper stem only', 'lower stem only'][cur.s];
  const N = value(cur), m = meaning(N);
  $('bN').textContent = N;
  $('bMean').textContent = m === null ? '? (unused value)' : m;
  $('bMean').classList.toggle('bad', m === null);
}

// ---- wiring ----
$('encIn').addEventListener('input', encode);
$('encGuides').addEventListener('change', () => { encode(); decode(); });
$('encToDec').addEventListener('click', () => { setNums(lastTokens.map(t => t[1])); $('decIn').scrollIntoView({ block: 'center' }); });
$('encSvg').addEventListener('click', downloadSVG);
$('decIn').addEventListener('input', decode);
$('decRow1').addEventListener('click', () => setNums(C.cipher.slice(0, C.rows[0])));
$('decAll').addEventListener('click', () => setNums(C.cipher));
$('decTwo').addEventListener('click', () => setNums(C.cipher2));
$('decBack').addEventListener('click', () => setNums(parseNums().nums.slice(0, -1)));
$('decClear').addEventListener('click', () => setNums([]));
$('bAdd').addEventListener('click', () => setNums([...parseNums().nums, value(cur)]));
$('bClear').addEventListener('click', () => loadBuilder(0));
for (const id of ['encStrip', 'decStrip']) $(id).addEventListener('click', e => {
  const c = e.target.closest('.tg'); if (!c) return;
  document.querySelectorAll('.tg.sel').forEach(x => x.classList.remove('sel'));
  c.classList.add('sel'); loadBuilder(+c.dataset.n);
});
buildControls(); loadBuilder(C.cipher[0]);
encode(); setNums(C.cipher.slice(0, C.rows[0]));
window.__jw = { tokenize, meaning, fields, value, pageSVG };     // exposed for testing
})();
</script>
'''.replace('__CFG__', TOOL_CFG)

# ---------------- second message section ----------------
_ou, _ap = value([0, 0, 1, 0, 0, 1]), value([1, 0, 0, 0, 0, 1])          # OU and apostrophe glyphs with the shared stroke removed
SECOND_HTML = f"""
<section id="second">
<h2>A second message</h2>
<p>u/jackwhitch posted a shorter message to r/Cipher, also titled
<a href="https://www.reddit.com/r/Cipher/comments/1sg2794/is_this_solvable/">“Is this solvable?”</a>.
It uses the same rule, and every one of its {len(G2)} glyphs decodes to a valid pair. As drawn, it reads:</p>
<div class="plain">{plain2_lines}</div>
<p>The creator replied that this is close but not right. Re-reading every glyph from scratch with the same decoder gives the same
{len(G2)} values. Every ink stroke in the photo belongs to an arm in the reading, and every arm in the reading has ink under it.
The only choices are the strokes shared by two neighbouring glyphs, explained below, and every other split gives nonsense.
So the difference lies in what was drawn, not in the decoding.</p>

<h3 style="font-size:16px;margin:18px 0 4px">Likely intended text</h3>
<div class="plain" style="border-left-color:var(--warn)">{intended2_lines}</div>
<p>This is the saying usually attributed to James Dean (“Dream as if you'll live forever, live as if you'll die today”), in the
writer's wording. Encoded with the same rule it takes {len(full2)} glyphs, and the run ␣L IV E␣ (“ LIVE ”) appears in it twice.
The photo is exactly those {len(full2)} glyphs with one run of {SKIP} left out. The missing run is the stretch from one
␣L IV E␣ to the next, so whoever copied the glyphs jumped from the first “live” to the second. That is the classic slip of skipping
between two copies of a repeated phrase.
The fit works only if “forever” is followed by punctuation and a space. Without them, the second half splits into different
pairs from the ones drawn. A comma, a full stop and a colon fit equally well, so the comma here is a guess.</p>
<p class="small muted">The full saying, glyph by glyph. <span style="color:var(--warn)">Orange</span>: the {SKIP} glyphs that are
not in the drawing. Because ␣L IV E␣ repeats, the gap could equally be placed one, two or three glyphs earlier.</p>
<div class="row">{skip_cards}</div>

<figure class="photo"><img src="img/cipher2_read.jpg" alt="The second message with the reading drawn over each glyph">
<figcaption>The reading drawn back over the photo. Red and blue alternate from glyph to glyph, and the numbers match the cards below.
Every ink stroke is covered, and no drawn line lacks ink under it.
(<a href="cipher2.jpg">Photo without the overlay</a>.)</figcaption></figure>

<h3 style="font-size:16px;margin:18px 0 4px">How it differs from the long message</h3>
<ul>
<li><b>Placement.</b> In the long message each glyph is centred on a ruled line, with its two hubs in the spaces above and below.
Here the hubs sit on the ruled lines and the stems meet halfway between them. The glyphs themselves are the same.</li>
<li><b>Joined strokes.</b> The glyphs are packed so closely that arms of neighbouring glyphs meet and look like one stroke. In each
“YOU'RE”, the floor of the ⊔ shape is OU's right horizontal arm plus the next glyph's left horizontal arm. The lid of the box in
each “GONNA” is ON's right arm plus NA's left arm. The V shapes below the line are outward arms from two neighbours.
One arm reaches about {DX} px in the photo, and each of these strokes is about twice that. The text confirms the split. If the
⊔ floor belonged to OU alone, the next glyph would read {html.escape(meaning(_ap))} (“YOUZ RE”). If it belonged to the next glyph alone,
OU would read {meaning(_ou)}.</li>
<li><b>A new value.</b> Glyphs 8 and 20 are N = 801, which the long message never uses. Each has the upper-left arm outward,
the lower-left arm horizontal and only the lower stem. Both sit between OU and RE, so 801 must be the apostrophe of “YOU'RE”.</li>
<li><b>Pencil marks.</b> A few faint grey lines, near glyphs 13–15 and 26, are much lighter than the ink. They look erased, so
the reading ignores them.</li>
</ul>

<h3 style="font-size:16px;margin:18px 0 4px">Glyph by glyph</h3>
<p class="small muted">As in the long message: the photo crop, a clean redrawing, the decoded pair (␣ = space) and N.
<span style="color:var(--blue)">Blue</span> marks the new apostrophe value.</p>
<div>{rows2_html}</div>
</section>
"""
PAGE = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>jackwhitch's glyph cipher: solved</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--blue:#1d4ed8;--blue-soft:#e0e9fb;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme: dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2618;--blue:#7aa2f7;--blue-soft:#1d2840}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1100px;margin:0 auto;padding:0 24px}} header{{padding-top:28px}} main{{padding-bottom:80px}}
h1{{font-size:26px;margin:0 0 4px}} h1 .sub{{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}}
h2{{font-size:20px;margin:0 0 6px}} section{{margin-top:38px}} a{{color:var(--accent)}} p{{margin:6px 0 10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}}
.plain{{font:600 18px/1.6 var(--mono);background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 20px;margin:12px 0}}
.mono{{font-family:var(--mono)}} .muted{{color:var(--muted)}} .small{{font-size:13px}}
table{{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px}}
th,td{{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}} td.n{{text-align:right}}
th{{background:var(--soft);font-size:12.5px;color:var(--muted);font-weight:600}}
.demo td{{text-align:center}} .demo .mono{{font-weight:700}}
.gsvg{{color:var(--ink)}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:20px;align-items:start}} @media (max-width:820px){{.twocol{{grid-template-columns:1fr}}}}
figure.photo{{margin:8px 0}} figure.photo img{{max-width:100%;border:1px solid var(--line);border-radius:8px}} figure.photo figcaption{{font-size:13px;color:var(--muted)}}
.row{{display:flex;flex-wrap:wrap;gap:3px;align-items:flex-start;padding:8px 0;border-bottom:1px dashed var(--line)}}
.rn{{width:16px;font-weight:700;color:var(--muted);align-self:center}}
figure.gc{{margin:0;width:59px;text-align:center;background:var(--soft);border-radius:6px;padding:3px 2px;border:1px solid transparent}}
figure.gc img{{height:70px;max-width:55px;object-fit:cover;border-radius:3px;display:block;margin:0 auto}}
figure.gc .dg{{height:46px}} figure.gc figcaption b{{display:block;font:700 15px var(--mono);color:var(--good)}} figure.gc figcaption span{{font:11px var(--mono);color:var(--muted)}}
figure.gc.slip{{border-color:var(--warn);background:var(--warn-soft)}} figure.gc.slip b{{color:var(--warn)}}
figure.gc.corr{{border-color:var(--blue);background:var(--blue-soft)}}
ul li{{margin:4px 0}}
{TOOL_CSS}</style>
</head>
<body>
<header>
<h1>jackwhitch's glyph cipher<span class="sub">Hand-drawn two-part glyphs on lined paper, by u/jackwhitch. The long message was posted to r/codes as
<a href="https://www.reddit.com/r/codes/comments/1t0xajw/is_this_solvable/">“Is this solvable?”</a> and to r/Cipher as
<a href="https://www.reddit.com/r/Cipher/comments/1stms7g/made_a_weird_replacement_cipher/">“Made a weird replacement cipher”</a>.
A short <a href="#second">second message</a> was posted to r/Cipher as
<a href="https://www.reddit.com/r/Cipher/comments/1sg2794/is_this_solvable/">“Is this solvable?”</a>.</span></h1>
<div class="status">Both messages decoded: each glyph is a base-4 number for a pair of characters</div>
<p class="small" style="margin-top:10px"><a href="#second">The second message →</a> &nbsp;·&nbsp; <a href="#tool">Try the encoder/decoder →</a></p>
</header>
<main>
<section>
<h2>Plaintext</h2>
<div class="plain">{plain_lines}</div>
<p>This is L's monologue about monsters from <i>Death Note</i>, in a slightly shortened wording. Wikiquote lists it under <i>Death Note Relight 2: L's Successors</i>.
The encoding uses no key. Every glyph is a number in base 4, and the number names a pair of characters.
{n_ok} of the {len(G)} glyphs give exactly the expected pair. The other four are drawing slips by the writer, listed below.</p>
</section>

<section>
<h2>How a glyph encodes two characters</h2>
<div class="twocol">
<div>
<p>Each glyph sits across a ruled line: an upper half above it and a lower half below. Each half is a small hub with a left and a right arm, and a stem
running to the ruled line. An arm is either absent or drawn in one of three directions, which gives four digits from 0 to 3:</p>
<table class="demo">{arm_demo}</table>
<p>The two stems together give a fifth digit <i>s</i>: no stems = 0, both = 1, upper only = 2, lower only = 3.</p>
<table class="demo"><tr><th>stems</th>{stem_demo}</tr></table>
</div>
<div>
<p>The digits form one number:</p>
<p class="mono" style="font-size:17px">N = UL + 4·UR + 16·LL + 64·(LR + 4·s)</p>
<table>
<tr><th>N</th><th>meaning</th></tr>
<tr><td class="mono">0 – 675</td><td>two letters: N = 26·a + b, with A = 0 … Z = 25</td></tr>
<tr><td class="mono">679 + a</td><td>a single letter (seen: N, S)</td></tr>
<tr><td class="mono">715 + b</td><td>space, then a letter</td></tr>
<tr><td class="mono">744 + a</td><td>a letter, then a space</td></tr>
<tr><td class="mono">771 / 772</td><td>full stop / comma</td></tr>
<tr><td class="mono">796</td><td>colon (only one in the text, so this value is inferred)</td></tr>
<tr><td class="mono">801</td><td>apostrophe (only in the <a href="#second">second message</a>, in YOU'RE)</td></tr>
</table>
<p>Worked example, glyph 1:</p>
{example}
</div>
</div>
<p class="small muted">This matches the creator's hints in the thread. “Each symbol represents up to two characters in a specific sequence … there is only one symbol for N
… but there is also a symbol for NA, NB, NC, or even N[space].” “There” is the first three blocks. With the pattern, “you could likely guess what Q is”.
And separating the top from the bottom “does not help determine the message”, because the first letter is spread over several digits.</p>
</section>

<section>
<h2>Glyph by glyph</h2>
<p>Each card shows the glyph from the photo, a clean redrawing from the transcription, the decoded pair (␣ = space) and its value N.
<span style="color:var(--warn)">Orange</span>: a writer's slip, shown with the intended pair. <span style="color:var(--blue)">Blue</span>: a glyph whose
transcription was corrected against the photo (glyph 39 has an upper-left diagonal, glyph 61 an upper-right horizontal, both missed before).</p>
<div>{rows_html}</div>
</section>

<section>
<h2>Writer's slips</h2>
<table><tr><th>glyph</th><th>as drawn</th><th>intended</th><th>note</th></tr>{slip_rows}</table>
<p class="small muted">Wording against the usual English version of the quote: “take children” (some versions say “abduct”) is fixed by the glyph count and
confirmed by KE. There is no ellipsis or comma after “and then”, and no space after the colon.</p>
</section>
{SECOND_HTML}
{TOOL_HTML}
<section>
<h2>Source</h2>
<figure class="photo"><img src="img/cipher_small.jpg" alt="The cipher on lined notebook paper" style="max-width:520px"><figcaption>The long message as posted (downsized). The second message is shown in its own section above.</figcaption></figure>
<p class="small">Files: <code>build_solution.py</code> (this page: decoding rule, corrections, slips, crops), <code>glyphs.json</code> (line-by-line transcription of all 118 glyphs),
<code>cipher.jpg</code>, <code>reddit.pdf</code> (the r/codes thread), <code>cipher2.jpg</code> (the second message; its reading is the
<code>G2</code> table in <code>build_solution.py</code>).</p>
</section>
</main>
{TOOL_JS}
</body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf8').write(PAGE)
print(n_ok, plain)
