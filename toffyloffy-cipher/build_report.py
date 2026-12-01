"""Build index.html and img/ for u/toffyloffy's glyph letter (r/Cipher 1y9v1gn, "I need help pls").
Inputs (work/): transcription.txt (reading order + tokens), glyphs.json (box of every glyph,
made by work/seg.py), circles.json (half-circle orientation check), solver_runs.txt.
Run: /opt/homebrew/bin/python3.11 build_report.py
"""
import os, json, base64, io, html, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'work')
IMG = os.path.join(HERE, 'img')
os.makedirs(IMG, exist_ok=True)
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
GREEN, ORANGE, BLUE, GREY = (31, 111, 67), (194, 65, 12), (37, 99, 175), (110, 110, 110)

photo = Image.open(os.path.join(HERE, 'original.jpg')).convert('L')
PW, PH = photo.size
G = json.load(open(os.path.join(W, 'glyphs.json')))
CIRC = json.load(open(os.path.join(W, 'circles.json')))
assert not CIRC['mismatches']

# ---------------------------------------------------------------- segments
SEG = []          # in reading order
for l in open(os.path.join(W, 'transcription.txt')):
    if l.startswith('#') or ':' not in l: continue
    head, toks = l.split(':', 1)
    name, d = head.split()[:2]
    SEG.append(dict(name=name, dir=d, toks=toks.split(), glyphs=[g for g in G if g['line'] == name]))
for s in SEG: assert [g['tok'] for g in s['glyphs']] == s['toks']

import cv2
INKA = np.array(photo) < 140
def tight(g):
    """Shrink a glyph's box to its own strokes: inside the box keep the biggest ink component and any
    component that is large or sits inside/next to it; stray ends of neighbouring lines drop out."""
    x0, y0, x1, y1 = g['box']
    sub = INKA[y0:y1, x0:x1].astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(sub, 8)
    if n <= 2: return list(g['box'])
    big = max(range(1, n), key=lambda k: st[k, 4])
    bx, by, bw, bh, ba = st[big]
    keep = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        near = x < bx + bw + 6 and x + w > bx - 6 and y < by + bh + 6 and y + h > by - 6
        if k == big or (a >= 0.25 * ba and near) or (a >= 6 and near and x >= bx - 2 and x + w <= bx + bw + 2):
            keep.append(k)
    ys, xs = np.nonzero(np.isin(lab, keep))
    return [int(x0 + xs.min()), int(y0 + ys.min()), int(x0 + xs.max() + 1), int(y0 + ys.max() + 1)]
for g in G:
    if g['tok'] not in ('|', '-'): g['box'] = tight(g)

WHERE = {
    'C1': 'left side, column 1 (outermost), top to bottom', 'R1': 'top, row 1 (outermost)',
    'C2': 'left side, column 2', 'R2': 'top, row 2', 'C3': 'left side, column 3', 'R3': 'top, row 3',
    'C4': 'left side, column 4', 'R4': 'top, row 4 (innermost)', 'C5': 'left side, column 5 (innermost)',
    'C6': 'right side, column 1 (innermost)', 'B1': 'bottom, row 1 (innermost)', 'C7': 'right side, column 2',
    'B2': 'bottom, row 2', 'C8': 'right side, column 3', 'B3': 'bottom, row 3 (outermost)',
    'C9': 'right side, column 4 (outermost)'}
# letters as written, with my word division (the writer's spacing is irregular)
WRITTEN = {
    'C1': 'I PROMIE THAT THIS WILL BE THE', 'R1': 'LAST LETTER TAHAT IM GOING TO GIVE YOU',
    'C2': 'YOU DONT KNOW HOW MUCH I LOVE YOU', 'R2': 'YOURE THE ONE WHO IS ALWAYS THERE FOR',
    'C3': 'ME BEFORE - I WISED YOU THE', 'R3': 'BEST OF ALL THIS WORLD COULD GIVE',
    'C4': 'YOU MADE ME A BETTER PERS', 'R4': 'ON | YOU MADE ME STROGNER', 'C5': 'THANK YOU FOR ALL THE',
    'C6': 'HAPPY MEMORIES WEVE', 'B1': 'MADE # TOGETHER | I DONT KNOW WHATS', 'C7': 'GOING ON FOR YOU RIGHT',
    'B2': 'KNOW | BUT I HOPE YOURE OKAY | THANK YOU', 'C8': 'FOR ALL THE LESSNS N LOVE',
    'B3': 'THAT YOU GAVE ME I HAVE LOVED YOU SINCE', 'C9': 'WE WERE - @'}
READING = {
    'C1': 'I promi<i>s</i>e that this will be the', 'R1': 'last letter that I’m going to give you.',
    'C2': 'You don’t know how much I love you.', 'R2': 'You’re the one who is always there for',
    'C3': 'me before. I wis<i>h</i>ed you the', 'R3': 'best of all this world could give.',
    'C4': 'You made me a better pers‑', 'R4': '‑on. You made me stronger.', 'C5': 'Thank you for all the',
    'C6': 'happy memories we’ve', 'B1': 'made together. I don’t know what’s', 'C7': 'going on for you right',
    'B2': 'now, but I hope you’re okay. Thank you', 'C8': 'for all the less<i>o</i>ns <i>a</i>n<i>d</i> love',
    'B3': 'that you gave me. I have loved you since', 'C9': 'we were —'}
tokletter = lambda t: {'M0': 'M', 'T2': 'T', 'E*': 'E'}.get(t, t)
for s in SEG:   # the written string must match the tokens exactly
    assert WRITTEN[s['name']].replace(' ', '') == ''.join(tokletter(t) for t in s['toks']), s['name']

# glyphs to flag: (segment, index) -> note
SLIP = {('R1', 11): 'extra A: TAHAT for THAT', ('R4', 16): 'G and N written in the wrong order; a curved mark under them',
        ('R4', 17): 'G and N written in the wrong order; a curved mark under them', ('R4', 18): 'E squeezed into the R',
        ('B1', 4): 'blacked-out glyph (a correction)', ('B2', 0): 'KNOW written for NOW',
        ('C8', 15): 'N with a small 3-like mark under it; LESSNS N for LESSONS AND'}
VARIANT = {(sg['name'], i): {'M0': 'M drawn without its arch', 'T2': 'T drawn as a star'}[t]
           for sg in SEG for i, t in enumerate(sg['toks']) if t in ('M0', 'T2')}
assert len(VARIANT) == 3
_tok = {(sg['name'], i): t for sg in SEG for i, t in enumerate(sg['toks'])}
assert [_tok[k] for k in SLIP] == ['A', 'G', 'N', 'E*', '#', 'K', 'N'], [_tok[k] for k in SLIP]

# ---------------------------------------------------------------- glyph crops
def crop(g, pad=3, mask=True):
    x0, y0, x1, y1 = g['box']
    a = np.array(photo.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))).astype(float)
    if mask:   # blank whatever lies outside the glyph's own box (neighbours' strokes)
        m = np.ones_like(a, bool); m[pad:pad + (y1 - y0), pad:pad + (x1 - x0)] = False; a[m] = 255
    a = np.clip((a - 60) * 255 / (215 - 60), 0, 255)          # flatten paper, darken ink
    return Image.fromarray(a.astype(np.uint8))

def scaled(im, h):
    w = max(1, round(im.width * h / im.height)); return im.resize((w, h), Image.LANCZOS)
def uni(im, f):
    return im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)

def isolation(g):
    x0, y0, x1, y1 = g['box']; p = 4
    a = np.array(photo.crop((x0 - p, y0 - p, x1 + p, y1 + p))) < 140
    inner = a[p:-p, p:-p].sum(); return inner / max(1, a.sum())

LETTERS = sorted({tokletter(g['tok']) for g in G if tokletter(g['tok']).isalpha()})
COUNT = collections.Counter(tokletter(g['tok']) for g in G)
CANON = {}
for L in LETTERS:
    inst = [g for g in G if g['tok'] == L]
    areas = sorted((g['box'][2] - g['box'][0]) * (g['box'][3] - g['box'][1]) for g in inst)
    med = areas[len(areas) // 2]
    CANON[L] = max(inst, key=lambda g: isolation(g) - abs((g['box'][2] - g['box'][0]) * (g['box'][3] - g['box'][1]) - med) / (4 * med))

def png_b64(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return base64.b64encode(b.getvalue()).decode()
CANON_B64 = {L: png_b64(scaled(crop(CANON[L]), 44)) for L in LETTERS}

font = ImageFont.truetype(FONT, 15); fsmall = ImageFont.truetype(FONT, 12)

# per-letter strip of instances (key table)
os.makedirs(os.path.join(IMG, 'key'), exist_ok=True)
for L in LETTERS:
    inst = [g for g in G if tokletter(g['tok']) == L][:14]
    cells = [uni(crop(g), 1.45) for g in inst]
    H = max(c.height for c in cells)
    out = Image.new('L', (sum(c.width + 8 for c in cells), H), 255)
    x = 0
    for c in cells: out.paste(c, (x, (H - c.height) // 2)); x += c.width + 8
    out.save(os.path.join(IMG, 'key', f'{L}.png'), optimize=True)

# segment strips: glyphs laid left to right, letter under each, wrapped at word gaps
os.makedirs(os.path.join(IMG, 'seg'), exist_ok=True)
F = 1.6; MAXW = 780; ROWH = 90; GA = 64
for s in SEG:
    words = WRITTEN[s['name']].split(' ')
    groups, k = [], 0
    for w in words:
        groups.append(list(range(k, k + len(w)))); k += len(w)
    cells = {i: uni(crop(g), F) for i, g in enumerate(s['glyphs'])}
    gw = lambda grp: sum(cells[i].width + 5 for i in grp)
    lines, cur = [], []
    for grp in groups:
        if cur and sum(gw(x) + 12 for x in cur) + gw(grp) > MAXW: lines.append(cur); cur = []
        cur.append(grp)
    lines.append(cur)
    width = max(sum(gw(x) + 12 for x in ln) for ln in lines) + 8
    out = Image.new('RGB', (width, ROWH * len(lines)), 'white'); d = ImageDraw.Draw(out)
    for r, ln in enumerate(lines):
        x = 4; top = r * ROWH
        for grp in ln:
            for i in grp:
                c = cells[i]; g = s['glyphs'][i]; t = g['tok']; key = (s['name'], i)
                out.paste(c.convert('RGB'), (x, top + 2 + max(0, (GA - c.height) // 2)))
                col = ORANGE if key in SLIP else BLUE if key in VARIANT else GREY if not tokletter(t).isalpha() else GREEN
                lab = {'|': '|', '-': '—', '#': '×', '@': '?'}.get(t, tokletter(t))
                d.text((x + c.width / 2, top + GA + 15), lab, fill=col, font=font, anchor='mm')
                if key in SLIP: d.line([(x, top + GA + 5), (x + c.width, top + GA + 5)], fill=ORANGE, width=2)
                x += c.width + 5
            x += 12
    out.save(os.path.join(IMG, 'seg', f'{s["name"]}.png'), optimize=True)

# ---------------------------------------------------------------- overlay SVG
SEGCOL = ['#c2410c', '#1d4ed8', '#047857', '#7c3aed', '#b45309', '#0e7490', '#be185d', '#4d7c0f',
          '#9333ea', '#dc2626', '#2563eb', '#059669', '#d97706', '#0891b2', '#db2777', '#65a30d']
svg = [f'<svg id="ov" viewBox="0 0 {PW} {PH}" xmlns="http://www.w3.org/2000/svg" role="img" '
       f'aria-label="The photo with each glyph boxed and labelled">',
       f'<image href="original.jpg" x="0" y="0" width="{PW}" height="{PH}"/>']
letters_layer, order_layer = ['<g class="lay-letters">'], ['<g class="lay-order">']
badges = []
LABEL_AT = {'C2': (224, 83), 'R3': (246, 117)}   # hand-placed: the top-left corner is crowded
for n, s in enumerate(SEG, 1):
    col = SEGCOL[n - 1]
    for i, g in enumerate(s['glyphs']):
        x0, y0, x1, y1 = g['box']; t = g['tok']; key = (s['name'], i)
        lab = {'|': '|', '-': '—', '#': '×', '@': '?'}.get(t, tokletter(t))
        cls = 'slip' if key in SLIP else 'var' if key in VARIANT else 'mark' if not tokletter(t).isalpha() else ''
        tip = f'{n}. {s["name"]} glyph {i + 1}: {lab}' + (f' ({SLIP.get(key) or VARIANT.get(key)})' if key in SLIP or key in VARIANT else '')
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        letters_layer.append(f'<g class="gl {cls}"><title>{html.escape(tip)}</title>'
                             f'<rect x="{x0 - 1}" y="{y0 - 1}" width="{x1 - x0 + 2}" height="{y1 - y0 + 2}" rx="2"/>'
                             f'<text x="{cx:.1f}" y="{cy:.1f}">{html.escape(lab)}</text></g>')
    xs = [g['box'][0] for g in s['glyphs']] + [g['box'][2] for g in s['glyphs']]
    ys = [g['box'][1] for g in s['glyphs']] + [g['box'][3] for g in s['glyphs']]
    bx0, by0, bx1, by1 = min(xs) - 3, min(ys) - 3, max(xs) + 3, max(ys) + 3
    order_layer.append(f'<rect x="{bx0}" y="{by0}" width="{bx1 - bx0}" height="{by1 - by0}" rx="5" '
                       f'style="fill:{col};stroke:{col}"/>')
    # arrow along the reading direction, number at the start
    if s['dir'] == 'r':
        yy = by1 + 2; ax0, ax1 = bx0 + 4, bx1 - 4
        order_layer.append(f'<line x1="{ax0}" y1="{yy}" x2="{ax1}" y2="{yy}" style="stroke:{col}" marker-end="url(#ah{n})"/>')
        lx, ly = bx0 - 13, (by0 + by1) / 2
    else:
        xx = bx1 + 2; ay0, ay1 = by0 + 4, by1 - 4
        order_layer.append(f'<line x1="{xx}" y1="{ay0}" x2="{xx}" y2="{ay1}" style="stroke:{col}" marker-end="url(#ah{n})"/>')
        lx, ly = (bx0 + bx1) / 2, by0 - 11
    if s['name'] == 'C1': lx, ly = bx0 - 12, by0 + 8
    if s['name'] in ('R2', 'R3', 'R4'): lx = bx0 - 11
    lx, ly = LABEL_AT.get(s['name'], (lx, ly))
    badges.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="10" style="fill:{col}"/>'
                  f'<text x="{lx:.1f}" y="{ly + 0.5:.1f}">{n}</text>')
defs = '<defs>' + ''.join(f'<marker id="ah{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
                          f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for n, c in enumerate(SEGCOL, 1)) + '</defs>'
svg.insert(1, defs)
svg += letters_layer + ['</g>'] + order_layer + badges + ['</g>', '</svg>']
OVERLAY = '\n'.join(svg)

# ---------------------------------------------------------------- page pieces
total_glyphs = sum(1 for g in G if tokletter(g['tok']).isalpha())
DESC = {
    'A': 'circle with a vertical stroke (Φ)', 'B': 'narrow triangle on a vertical stem', 'C': 'square with a diagonal',
    'D': 'tilde (~)', 'E': 'the digit 4', 'F': 'left arrow with a cross stroke on its shaft', 'G': 'circle, right half filled (◑)',
    'H': 'box crossed by a bar that sticks out (⊟); some drawn with two bars', 'I': 'λ with a long tail (ʎ)', 'K': 'asterisk',
    'L': 'small t', 'M': 'open box with an arch over its right side', 'N': 'the M glyph plus a small x at the end of the arch',
    'O': 'circle, left half filled (◐)', 'P': 'two stacked boxes (日)', 'R': 'A with a vertical stroke through the apex',
    'S': 'Σ joined to an O', 'T': 'downward triangle (▽); twice drawn as a star', 'U': 'the letter Y',
    'V': 'Ш; later written as an L with two crossbars', 'W': 'downward triangle around an inverted V, small circle on top',
    'Y': 'ʒ joined to an A'}
assert set(DESC) == set(LETTERS), set(LETTERS) ^ set(DESC)
key_rows = ''.join(
    f'<tr><td class="kl">{L}</td><td><img class="kg" src="data:image/png;base64,{CANON_B64[L]}" alt="glyph for {L}"></td>'
    f'<td>{DESC[L]}</td><td class="num">{COUNT[L]}</td><td><img class="ks" src="img/key/{L}.png" alt="instances of {L}"></td></tr>'
    for L in LETTERS)
seg_rows = ''.join(
    f'<tr><td class="num"><span class="dot" style="background:{SEGCOL[n - 1]}">{n}</span></td>'
    f'<td class="small">{WHERE[s["name"]]}</td>'
    f'<td><div class="scroll"><img src="img/seg/{s["name"]}.png" alt="glyphs of segment {n}"></div>'
    f'<div class="rd">{READING[s["name"]]}</div></td></tr>'
    for n, s in enumerate(SEG, 1))
FULL = ' '.join(READING[s['name']] for s in SEG).replace('‑ ‑', '')
solver = open(os.path.join(W, 'solver_runs.txt')).read()
draft_line = solver.split('\n')[1]
nO = sum(1 for c in CIRC['circles'] if c['tok'] == 'O'); nG = sum(1 for c in CIRC['circles'] if c['tok'] == 'G')
agree = [l for l in solver.splitlines() if l.startswith('letters agreeing')][0].split()[-1]
CFG = json.dumps({'g': CANON_B64}, separators=(',', ':'))

CSS = r'''
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--blue:#2563af;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme: dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2618;--blue:#7fb0f0}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1080px;margin:0 auto;padding:0 24px} header{padding-top:28px} main{padding-bottom:80px}
h1{font-size:26px;margin:0 0 4px} h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px} h3{font-size:16px;margin:18px 0 4px} section{margin-top:36px} a{color:var(--accent)} p{margin:6px 0 10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}
.plain{font:17px/1.65 Georgia,"Times New Roman",serif;background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 20px;margin:12px 0}
.plain i,.rd i{color:var(--warn);font-style:normal;text-decoration:underline dotted}
.mono{font-family:var(--mono)} .muted{color:var(--muted)} .small{font-size:13px}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px}
th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12.5px;color:var(--muted);font-weight:600}
td.num{text-align:right;font-family:var(--mono)} td.kl{font:700 18px var(--mono);color:var(--good);text-align:center}
img.kg{height:40px;background:#fff;border-radius:4px;padding:2px;display:block} img.ks{height:34px;background:#fff;border-radius:4px;display:block;max-width:420px;object-fit:cover;object-position:left}
.scroll{overflow-x:auto;padding:2px 0;max-width:800px} .scroll img{display:block;max-width:100%;height:auto;background:#fff;border-radius:4px}
.rd{font:15px/1.5 Georgia,"Times New Roman",serif;margin:2px 0 2px 4px}
.dot{display:inline-block;width:24px;height:24px;border-radius:50%;color:#fff;font:700 12.5px/24px var(--mono);text-align:center}
.figwrap{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px;margin:10px 0}
#ov{width:100%;height:auto;display:block;background:#fff;border-radius:6px}
#ov .gl rect{fill:#fff;fill-opacity:.80;stroke:#1f6f43;stroke-width:.8}
#ov .gl text{font:700 12px/1 ui-monospace,Menlo,monospace;fill:#1f6f43;text-anchor:middle;dominant-baseline:central;pointer-events:none}
#ov .gl.slip rect{stroke:#c2410c;fill:#fde7d9} #ov .gl.slip text{fill:#c2410c}
#ov .gl.var rect{stroke:#2563af} #ov .gl.var text{fill:#2563af}
#ov .gl.mark text{fill:#666}
#ov .gl:hover rect{fill-opacity:0}  #ov .gl:hover text{opacity:0}
#ov .lay-order rect{fill-opacity:.10;stroke-width:1.6} #ov .lay-order line{stroke-width:2.2}
#ov .lay-order text{font:700 11px ui-monospace,Menlo,monospace;fill:#fff;text-anchor:middle;dominant-baseline:central}
#ov.m-photo .lay-letters,#ov.m-photo .lay-order,#ov.m-letters .lay-order,#ov.m-order .lay-letters{display:none}
.modes{margin:0 0 8px;font-size:14px} .modes label{margin-right:16px;cursor:pointer}
.legend span{display:inline-block;padding:0 6px;border-radius:4px;margin-right:10px;font-size:13px}
ul.tight{margin:4px 0 10px;padding-left:22px} ul.tight li{margin:2px 0}
.tool{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}
.tool h3{margin-top:0}
.tool textarea{width:100%;font:15px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}
.tool button{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:6px 6px 0 0}
.tool button:hover{border-color:var(--accent)}
.glyphs{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px;min-height:64px;line-height:0;margin-top:8px}
.glyphs .w{display:inline-block;margin:0 14px 10px 0;white-space:nowrap}
.glyphs img{height:40px;margin-right:3px;vertical-align:bottom}
.glyphs .miss{display:inline-block;height:40px;width:26px;border:1.5px dashed #c2410c;border-radius:4px;margin-right:3px;vertical-align:bottom;color:#c2410c;font:700 14px/40px var(--mono);text-align:center}
.pal{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0}
.pal button{padding:2px 4px;background:#fff;line-height:0} .pal button img{height:34px}
.out{font:600 17px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:10px 0 4px;white-space:pre-wrap;min-height:2.2em}
pre.solver{white-space:pre-wrap;word-break:break-all;font:12.5px/1.5 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
'''

TOOL_JS = r'''
<script>
(function () {
const C = __CFG__, $ = id => document.getElementById(id);
const img = L => `<img src="data:image/png;base64,${C.g[L]}" alt="${L}" title="${L}">`;
// overlay modes
document.querySelectorAll('input[name="ovm"]').forEach(r => r.addEventListener('change', () => { $('ov').setAttribute('class', 'm-' + r.value); }));
// encoder
function enc() {
  const words = $('encIn').value.toUpperCase().replace(/[^A-Z\s]/g, '').split(/\s+/).filter(Boolean);
  $('encOut').innerHTML = words.map(w => '<span class="w">' + [...w].map(ch => C.g[ch] ? img(ch) : `<span class="miss" title="${ch} never appears in the letter, so its glyph is unknown">${ch}</span>`).join('') + '</span>').join('');
}
$('encIn').addEventListener('input', enc); enc();
// decoder: click glyphs
let typed = '';
const pal = $('pal');
Object.keys(C.g).forEach(L => { const b = document.createElement('button'); b.innerHTML = img(L); b.title = 'add this glyph'; b.onclick = () => { typed += L; show(); }; pal.appendChild(b); });
function show() { $('decOut').textContent = typed || ' '; }
$('decSpace').onclick = () => { typed += ' '; show(); };
$('decBack').onclick = () => { typed = typed.slice(0, -1); show(); };
$('decClear').onclick = () => { typed = ''; show(); };
show();
})();
</script>
'''.replace('__CFG__', CFG)

slips_html = '''<ul class="tight">
<li><b>TAHAT</b> for THAT (row 1): one A too many.</li>
<li><b>PROMIE</b> for PROMISE (left column 1): the S is missing.</li>
<li><b>WISED</b> for WISHED (left column 3): the H is missing.</li>
<li><b>STROGNER</b> (row 4): G and N are written in the wrong order, and a curved mark is drawn under that pair.
    It looks like a proofreader’s “swap these” sign. The E there is squeezed into the R that follows it.</li>
<li>A <b>blacked-out glyph</b> between MADE and TOGETHER (bottom row 1): a correction.</li>
<li><b>RIGHT KNOW</b> for “right now” (right column 2 → bottom row 2).</li>
<li><b>LESSNS N LOVE</b> (right column 3): most likely “lessons and love” with letters left out. The last N has a small
    3-like mark under it that I can’t explain. It may be part of a correction.</li>
<li>No apostrophes: IM, DONT, YOURE, WEVE, WHATS. The writer marks sentence breaks with a vertical bar in the rows and a
    horizontal bar in the columns (after BEFORE in left column 3, and after WE WERE).</li>
</ul>'''

PAGE = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>“Is this a curse?” glyph letter: solved</title>
<style>{CSS}</style>
</head>
<body>
<header>
<h1>“Is this a curse?” A glyph letter around an empty square
<span class="sub">Posted to r/Cipher by <a href="https://www.reddit.com/user/toffyloffy/">u/toffyloffy</a> as
<a href="https://www.reddit.com/r/Cipher/comments/1y9v1gn/i_need_help_pls/">“I need help pls”</a>:
“does anyone know how to decipher this? or is this even a cipher? baka curse na pala to huhu” (Tagalog: “maybe this is actually a curse”).</span></h1>
<div class="status">Solved: it isn’t a curse. It’s a goodbye love letter in English, written in a home-made alphabet with one glyph per letter.</div>
</header>
<main>

<section>
<h2>What it says</h2>
<div class="plain">{FULL}</div>
<p class="muted small">Punctuation and apostrophes are mine. Letters the writer left out are shown <i>like this</i>.
The letter stops at “we were”, followed by a dash and a small drawing (see <a href="#notes">notes</a>).</p>
</section>

<section>
<h2>The photo, glyph by glyph</h2>
<div class="figwrap">
<div class="modes"><label><input type="radio" name="ovm" value="letters" checked> letters on the glyphs</label>
<label><input type="radio" name="ovm" value="order"> reading order</label>
<label><input type="radio" name="ovm" value="photo"> photo only</label></div>
{OVERLAY.replace('<svg id="ov"', '<svg id="ov" class="m-letters"')}
<div class="legend small" style="margin-top:6px"><span style="color:var(--good)">green: letter</span>
<span style="color:var(--warn)">orange: writer’s slip</span><span style="color:var(--blue)">blue: unusual form of a letter</span>
<span class="muted">Hover a box to see the glyph under it.</span></div>
</div>
<p>The text runs in 16 lines that frame the empty square: five columns down the left side, four rows across the top,
three rows along the bottom and four columns down the right side. All glyphs stand upright. Columns read top to bottom and rows read left to right.
The order isn’t row by row. It alternates between columns and rows (switch to “reading order” above):</p>
<ul class="tight">
<li><b>Top-left half, working inward:</b> left column 1 → top row 1 → left column 2 → top row 2 → … → top row 4 → left column 5.</li>
<li><b>Bottom-right half, working outward:</b> right column 1 → bottom row 1 → right column 2 → bottom row 2 → … → bottom row 3 → right column 4.</li>
</ul>
<p>The sentences confirm this order because they run across the jumps: “…will be the | last letter…”, “…a better pers | on…”,
“…memories we’ve | made together…”, “…for you right | now…”, “…lessons and love | that you gave me…”,
“…loved you since | we were”.</p>
</section>

<section>
<h2>The alphabet</h2>
<p>There are {total_glyphs} letter glyphs, using 22 distinct letters. Each letter has its own glyph, so this is a simple substitution alphabet.
J, Q, X and Z never appear, so their glyphs can’t be recovered. Two glyphs differ only in which half is filled:
<span class="mono">◐</span> is O and <span class="mono">◑</span> is G. I checked all {nO + nG} half-filled circles in the photo by measuring
which half is darker. All {nO} O’s are dark on the left and all {nG} G’s are dark on the right. M and N are also nearly the same: N is M with a small extra x.</p>
<table>
<tr><th>letter</th><th>glyph</th><th>description</th><th>count</th><th>instances in the photo (first 14)</th></tr>
{key_rows}
</table>
</section>

<section>
<h2>Line by line</h2>
<p class="small muted">Glyphs are cut from the photo in reading order. Columns are laid out horizontally here. Each glyph’s letter is shown under it.
Word gaps are mine, because the writer’s spacing is irregular and the columns have none.</p>
<table>
<tr><th>#</th><th>where</th><th>glyphs and reading</th></tr>
{seg_rows}
</table>
</section>

<section>
<h2>Writer’s slips</h2>
{slips_html}
</section>

<section>
<h2>How it was solved</h2>
<p>I transcribed every mark into shape classes without assigning any letters, then ran a simulated-annealing substitution solver scored on English 5-gram
statistics (no word breaks, no cribs). On my first rough transcription it produced readable English straight away. That draft still had M and N in
one class and P and H partly merged, and it took the lines in the wrong order:</p>
<pre class="solver">{html.escape(draft_line)}</pre>
<p>“NADE ME” and “NUCH” showed where the merged M/N class needed splitting. The whole-sentence reading then fixed the order of the 16 lines.
As a final check, I gave the solver the finished transcription with every class renamed to an anonymous symbol. It agreed with the hand reading on
{float(agree) * 100:.1f}% of the glyphs. The only differences were the three one-off shapes (M without arch, the squeezed E, the star T), which a solver
can’t place from a single occurrence.</p>
</section>

<section class="tool">
<h3>Write in this alphabet</h3>
<textarea id="encIn" rows="2" spellcheck="false">I hope you're okay</textarea>
<div class="glyphs" id="encOut"></div>
<p class="small muted">The glyphs are cut from the letter. J, Q, X and Z show as dashed boxes because the letter never uses them.</p>
</section>

<section class="tool">
<h3>Read glyphs</h3>
<div class="pal" id="pal"></div>
<button id="decSpace">space</button><button id="decBack">⌫</button><button id="decClear">clear</button>
<div class="out" id="decOut"></div>
</section>

<section id="notes">
<h2>Notes</h2>
<ul class="tight">
<li>The last line ends <b>WE WERE —</b>, then a small drawing: three strokes rising from one point, two with arrow-like tips. It matches no letter
in the alphabet. It looks like a sign-off doodle (a little bouquet or a set of arrows), so the sentence “I have loved you since we were…” is left unfinished in the drawing.</li>
<li>Read in order, the letter is a farewell: the writer promises it is the last letter, thanks the reader, and hopes they are okay.
Nothing in it is a curse or a spell.</li>
<li>I didn’t find a published script with these shapes (Φ for A, 4 for E, Y for U, ʒA for Y, ◐/◑ for O/G). It looks like a
home-made or shared friend-group alphabet.</li>
<li>Working files are in <span class="mono">work/</span>: the transcription with reading order (<span class="mono">transcription.txt</span>), every glyph’s
box in the photo (<span class="mono">glyphs.json</span>, from <span class="mono">seg.py</span>), the circle check (<span class="mono">check_circles.py</span>)
and the solver runs (<span class="mono">solver_check.py</span>, <span class="mono">solver_runs.txt</span>).</li>
</ul>
</section>
</main>
{TOOL_JS}
</body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w').write(PAGE)
print('wrote index.html;', total_glyphs, 'letters;', len(SEG), 'segments')
