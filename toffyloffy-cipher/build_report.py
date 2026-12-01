"""Build index.html and img/ for u/toffyloffy's three-page glyph letter (r/Cipher 1y9v1gn, "I need help pls").
Inputs: page1.png .. page3.png (the pages of the PDF scan, rendered with its white-out stamps applied),
work/pN.txt (lines in reading order + tokens), work/pN_glyphs.json (box of every glyph, from work/seg.py),
work/circles.json (half-circle orientation check), work/solver_runs.txt (blind solver check).
Run: /opt/homebrew/bin/python3.11 build_report.py
"""
import os, json, base64, io, html, collections, colorsys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'work')
IMG = os.path.join(HERE, 'img')
for d in ('key', 'seg'): os.makedirs(os.path.join(IMG, d), exist_ok=True)
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
GREEN, ORANGE, BLUE, GREY = (31, 111, 67), (194, 65, 12), (37, 99, 175), (110, 110, 110)
PAGES = ['1', '2', '3']
PHOTO = {P: Image.open(os.path.join(HERE, f'page{P}.png')).convert('L') for P in PAGES}
INKA = {P: np.array(PHOTO[P]) < 140 for P in PAGES}
CIRC = json.load(open(os.path.join(W, 'circles.json')))
assert not CIRC['mismatches']
tokletter = lambda t: {'M0': 'M', 'T2': 'T', 'E*': 'E'}.get(t, t)
MARK = {'|': '|', '-': '—', '#': '×', '@': '?', ',': ','}
label = lambda t: MARK.get(t, tokletter(t))

# ---------------------------------------------------------------- segments
def tight(P, g):
    """Shrink a glyph's box to its own strokes (biggest ink blob plus blobs that are large or touch it)."""
    x0, y0, x1, y1 = g['box']
    sub = INKA[P][y0:y1, x0:x1].astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(sub, 8)
    if n <= 2: return list(g['box'])
    big = max(range(1, n), key=lambda k: st[k, 4])
    bx, by, bw, bh, ba = st[big]
    keep = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        near = x < bx + bw + 9 and x + w > bx - 9 and y < by + bh + 9 and y + h > by - 9
        if k == big or (a >= 0.25 * ba and near) or (a >= 12 and near and x >= bx - 3 and x + w <= bx + bw + 3):
            keep.append(k)
    ys, xs = np.nonzero(np.isin(lab, keep))
    return [int(x0 + xs.min()), int(y0 + ys.min()), int(x0 + xs.max() + 1), int(y0 + ys.max() + 1)]

SEG = {P: [] for P in PAGES}          # per page, in reading order
for P in PAGES:
    G = json.load(open(os.path.join(W, f'p{P}_glyphs.json')))
    for g in G:
        if g['tok'] not in ('|', '-', ','): g['box'] = tight(P, g)
    for l in open(os.path.join(W, f'p{P}.txt')):
        if l.startswith('#') or ':' not in l: continue
        head, toks = l.split(':', 1)
        name, d = head.split()[:2]
        gl = [g for g in G if g['line'] == name]
        assert [g['tok'] for g in gl] == toks.split(), (P, name)
        SEG[P].append(dict(page=P, name=name, dir=d, toks=toks.split(), glyphs=gl))
ALLG = [(s['page'], s['name'], i, g) for P in PAGES for s in SEG[P] for i, g in enumerate(s['glyphs'])]

def col_label(n, k):
    return {'L': 'left side, column', 'C': 'left side, column', 'T': 'top, row', 'R': 'right side, column', 'B': 'bottom, row'}[k] + f' {n}'
WHERE = {
    ('1', 'C1'): 'left column 1 (outermost)', ('1', 'R1'): 'top row 1 (outermost)', ('1', 'C2'): 'left column 2',
    ('1', 'R2'): 'top row 2', ('1', 'C3'): 'left column 3', ('1', 'R3'): 'top row 3', ('1', 'C4'): 'left column 4',
    ('1', 'R4'): 'top row 4 (innermost)', ('1', 'C5'): 'left column 5 (innermost)', ('1', 'C6'): 'right column 1 (innermost)',
    ('1', 'B1'): 'bottom row 1 (innermost)', ('1', 'C7'): 'right column 2', ('1', 'B2'): 'bottom row 2',
    ('1', 'C8'): 'right column 3', ('1', 'B3'): 'bottom row 3 (outermost)', ('1', 'C9'): 'right column 4 (outermost)',
    ('3', 'L1'): 'left column 1', ('3', 'T1'): 'top row 1', ('3', 'L2'): 'left column 2', ('3', 'T2'): 'top row 2'}
for n in range(1, 7): WHERE[('2', f'L{n}')] = f'left column {n}' + (' (outermost)' if n == 1 else ' (innermost)' if n == 6 else '')
for n in range(1, 9): WHERE[('2', f'T{n}')] = f'top row {n}' + (' (outermost)' if n == 1 else ' (innermost)' if n == 8 else '')
for n in range(1, 6): WHERE[('2', f'R{n}')] = f'right column {n}' + (' (innermost)' if n == 1 else ' (outermost)' if n == 5 else '')
for n in range(1, 6): WHERE[('2', f'B{n}')] = f'bottom row {n}' + (' (innermost)' if n == 1 else ' (outermost)' if n == 5 else '')
WHERE[('2', 'T8b')] = 'tucked under top row 8'

# letters as written, with my word division (the writer's spacing is irregular)
WRITTEN = {
    ('1', 'C1'): 'I PROMIE THAT THIS WILL BE THE', ('1', 'R1'): 'LAST LETTER TAHAT IM GOING TO GIVE YOU',
    ('1', 'C2'): 'YOU DONT KNOW HOW MUCH I LOVE YOU', ('1', 'R2'): 'YOURE THE ONE WHO IS ALWAYS THERE FOR',
    ('1', 'C3'): 'ME BEFORE - I WISED YOU THE', ('1', 'R3'): 'BEST OF ALL THIS WORLD COULD GIVE',
    ('1', 'C4'): 'YOU MADE ME A BETTER PERS', ('1', 'R4'): 'ON | YOU MADE ME STROGNER', ('1', 'C5'): 'THANK YOU FOR ALL THE',
    ('1', 'C6'): 'HAPPY MEMORIES WEVE', ('1', 'B1'): 'MADE # TOGETHER | I DONT KNOW WHATS', ('1', 'C7'): 'GOING ON FOR YOU RIGHT',
    ('1', 'B2'): 'KNOW | BUT I HOPE YOURE OKAY | THANK YOU', ('1', 'C8'): 'FOR ALL THE LESSNS N LOVE',
    ('1', 'B3'): 'THAT YOU GAVE ME I HAVE LOVED YOU SINCE', ('1', 'C9'): 'WE WERE - @',
    ('2', 'L1'): 'AND I WILL NEVER STOP LOVING YOU', ('2', 'T1'): 'AS MY BEST FRIEN | YOU CAN STILL CALL AND TEXT',
    ('2', 'L2'): 'ME - YOU CAN STILL COUNT ON ME', ('2', 'T2'): 'WE CAN STILL TALK BUT NOT THE WAY WE WERE BEFORE',
    ('2', 'L3'): 'WERE GROWING OLDER WERE', ('2', 'T3'): 'HAVING LOTS AND RESPOSNIBILITIES TO DO',
    ('2', 'L4'): 'I ALWAYS UNDERSAND YOU', ('2', 'B3'): 'SRRY IF SOMETIMES I WASNT THERE FOR',
    ('2', 'R3'): 'YOU FOR THE REASON', ('2', 'R4'): 'THAT I AM ALWAYS BUSY ON', ('2', 'R5'): 'MY WORK - I HOPE U UNDERSTAND',
    ('2', 'B4'): 'I WILL ALWAYS WILL | I WILL ALWAYS TRY MY', ('2', 'T4'): 'BEST TO MAKE YOU LAUGH AND MAKE YOU',
    ('2', 'B5'): 'HAPPY BECAUS WHEN I REALIZED THAT I JUST', ('2', 'T5'): 'MADE YOUR DAY BRIGHTYNS MINE',
    ('2', 'T6'): 'THANK YOU FOR ALL THE YERS , MONTHS', ('2', 'L5'): 'AND DAYS THAT YOU',
    ('2', 'B2'): 'MAD#E MY HERTH HAPPY AS WELL AS', ('2', 'R2'): 'MY BUTTERFLIES IN', ('2', 'T7'): 'MY STOMACH | YOU MAY NOT',
    ('2', 'L6'): 'LIKE ME AS YOUR', ('2', 'B1'): 'SOULMATE I WILL STILL BE HERE', ('2', 'R1'): 'AS YOUR FRIEND',
    ('2', 'T8'): 'BECAUSE THATS HOW FRINSHIPS', ('2', 'T8b'): 'WORK',
    ('3', 'L1'): 'SORRY I CANT HUG YOU - SRRY IF I', ('3', 'T1'): 'WASNT THERE WHEN YOU AR CR#YING SILENTLY',
    ('3', 'L2'): 'AT NIGHT - SORRY IF I CANT', ('3', 'T2'): 'HOLD YOR HAN ,'}
READING = {
    ('1', 'C1'): 'I promi<i>s</i>e that this will be the', ('1', 'R1'): 'last letter that I’m going to give you.',
    ('1', 'C2'): 'You don’t know how much I love you.', ('1', 'R2'): 'You’re the one who is always there for',
    ('1', 'C3'): 'me before. I wis<i>h</i>ed you the', ('1', 'R3'): 'best of all this world could give.',
    ('1', 'C4'): 'You made me a better pers‑', ('1', 'R4'): '‑on. You made me stronger.', ('1', 'C5'): 'Thank you for all the',
    ('1', 'C6'): 'happy memories we’ve', ('1', 'B1'): 'made together. I don’t know what’s', ('1', 'C7'): 'going on for you right',
    ('1', 'B2'): 'now, but I hope you’re okay. Thank you', ('1', 'C8'): 'for all the less<i>o</i>ns <i>a</i>n<i>d</i> love',
    ('1', 'B3'): 'that you gave me. I have loved you since', ('1', 'C9'): 'we were —',
    ('2', 'L1'): 'and I will never stop loving you', ('2', 'T1'): 'as my best frien<i>d</i>. You can still call and text',
    ('2', 'L2'): 'me — you can still count on me.', ('2', 'T2'): 'We can still talk, but not the way we were before.',
    ('2', 'L3'): 'We’re growing older, we’re', ('2', 'T3'): 'having lots and responsibilities to do.',
    ('2', 'L4'): 'I always unders<i>t</i>and you.', ('2', 'B3'): 'S<i>o</i>rry if sometimes I wasn’t there for',
    ('2', 'R3'): 'you, for the reason', ('2', 'R4'): 'that I am always busy on', ('2', 'R5'): 'my work — I hope U understand.',
    ('2', 'B4'): 'I will, always will. I will always try my', ('2', 'T4'): 'best to make you laugh and make you',
    ('2', 'B5'): 'happy, becaus<i>e</i> when I realized that I just', ('2', 'T5'): 'made your day, bright<i>e</i>ns mine.',
    ('2', 'T6'): 'Thank you for all the ye<i>a</i>rs, months', ('2', 'L5'): 'and days that you',
    ('2', 'B2'): 'made my he<i>a</i>rt happy as well as', ('2', 'R2'): 'my butterflies in', ('2', 'T7'): 'my stomach. You may not',
    ('2', 'L6'): 'like me as your', ('2', 'B1'): 'soulmate, I will still be here', ('2', 'R1'): 'as your friend,',
    ('2', 'T8'): 'because that’s how fri<i>e</i>n<i>d</i>ships', ('2', 'T8b'): 'work.',
    ('3', 'L1'): 'Sorry I can’t hug you — s<i>o</i>rry if I', ('3', 'T1'): 'wasn’t there when you ar<i>e</i> crying silently',
    ('3', 'L2'): 'at night — sorry if I can’t', ('3', 'T2'): 'hold yo<i>u</i>r han<i>d</i>,'}
for P in PAGES:
    for s in SEG[P]:   # the written string must match the tokens exactly
        assert WRITTEN[(P, s['name'])].replace(' ', '') == ''.join(tokletter(t) for t in s['toks']), (P, s['name'])
assert set(WRITTEN) == set(READING) == {(P, s['name']) for P in PAGES for s in SEG[P]} <= set(WHERE)

# glyphs to flag: (page, line, index) -> note
SLIP = {
    ('1', 'R1', 11): 'extra A: TAHAT for THAT',
    ('1', 'R4', 16): 'G and N written in the wrong order; a curved mark under them',
    ('1', 'R4', 17): 'G and N written in the wrong order; a curved mark under them', ('1', 'R4', 18): 'E squeezed into the R',
    ('1', 'B1', 4): 'blacked-out glyph (a correction)', ('1', 'B2', 0): 'KNOW written for NOW',
    ('1', 'C8', 15): 'N with a small 3-like mark under it; LESSNS N for LESSONS AND',
    ('2', 'T1', 11): 'E drawn inside the N; FRIEN has no D',
    ('2', 'T3', 18): 'S and N written in the wrong order; a curved mark under them',
    ('2', 'T3', 19): 'S and N written in the wrong order; a curved mark under them',
    ('2', 'L4', 12): 'T missing: UNDERSAND', ('2', 'B3', 0): 'O missing: SRRY', ('2', 'T6', 18): 'A missing: YERS',
    ('2', 'B5', 10): 'E missing: BECAUS', ('2', 'T5', 17): 'the Y glyph where E belongs: BRIGHTYNS for BRIGHTENS',
    ('2', 'B2', 3): 'blacked-out glyph (a correction)', ('2', 'B2', 9): 'R drawn over another glyph; HEART is written HERT',
    ('2', 'B2', 11): 'stray H between HEART and HAPPY', ('2', 'T8', 18): 'E and D missing: FRINSHIPS',
    ('2', 'R5', 1): 'Y drawn over another glyph (a correction)',
    ('3', 'L1', 17): 'O missing: SRRY', ('3', 'T1', 18): 'E missing: AR for ARE', ('3', 'T1', 21): 'scribbled-over glyph (a correction)',
    ('3', 'T2', 6): 'U missing: YOR', ('3', 'T2', 9): 'D missing: HAN'}
VARIANT = {(s['page'], s['name'], i): {'M0': 'M drawn without its arch', 'T2': 'T drawn as a star'}[t]
           for P in PAGES for s in SEG[P] for i, t in enumerate(s['toks']) if t in ('M0', 'T2')}
VARIANT.update({('2', 'T1', 34): 'the only X in the letter', ('2', 'B5', 21): 'the only Z in the letter',
                ('2', 'B5', 29): 'the only J in the letter: a Π joined to a Y'})
_tok = {(s['page'], s['name'], i): t for P in PAGES for s in SEG[P] for i, t in enumerate(s['toks'])}
assert [_tok[k] for k in SLIP] == ['A', 'G', 'N', 'E*', '#', 'K', 'N', 'E*', 'S', 'N', 'S', 'S', 'E', 'S', 'Y', '#', 'R', 'H', 'N',
                                   'Y', 'S', 'R', '#', 'R', 'N'], [_tok[k] for k in SLIP]
assert [_tok[k] for k in [('2', 'T1', 34), ('2', 'B5', 21), ('2', 'B5', 29)]] == ['X', 'Z', 'J']

# ---------------------------------------------------------------- glyph crops
def crop(P, g, pad=3, mask=True):
    x0, y0, x1, y1 = g['box']
    a = np.array(PHOTO[P].crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))).astype(float)
    if mask:   # blank whatever lies outside the glyph's own box (neighbours' strokes)
        m = np.ones_like(a, bool); m[pad:pad + (y1 - y0), pad:pad + (x1 - x0)] = False; a[m] = 255
    a = np.clip((a - 60) * 255 / (215 - 60), 0, 255)          # flatten paper, darken ink
    return Image.fromarray(a.astype(np.uint8))

def scaled(im, h):
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
def uni(im, f):
    return im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)

def isolation(P, g):
    x0, y0, x1, y1 = g['box']; p = 6
    a = np.array(PHOTO[P].crop((x0 - p, y0 - p, x1 + p, y1 + p))) < 140
    return a[p:-p, p:-p].sum() / max(1, a.sum())

LETTERS = sorted({tokletter(g['tok']) for _, _, _, g in ALLG if tokletter(g['tok']).isalpha()})
COUNT = collections.Counter(tokletter(g['tok']) for _, _, _, g in ALLG)
CANON = {}
for L in LETTERS:
    inst = [(P, g) for P, _, _, g in ALLG if g['tok'] == L]
    area = lambda g: (g['box'][2] - g['box'][0]) * (g['box'][3] - g['box'][1])
    med = sorted(area(g) for _, g in inst)[len(inst) // 2]
    CANON[L] = max(inst, key=lambda pg: isolation(*pg) - abs(area(pg[1]) - med) / (4 * med))

def png_b64(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return base64.b64encode(b.getvalue()).decode()
CANON_B64 = {L: png_b64(scaled(crop(*CANON[L]), 44)) for L in LETTERS}
font = ImageFont.truetype(FONT, 15)

# per-letter strip of instances (key table): up to 14, spread over the three pages
for L in LETTERS:
    inst = [(P, g) for P, _, _, g in ALLG if tokletter(g['tok']) == L]
    if len(inst) > 14: inst = [inst[round(k * (len(inst) - 1) / 13)] for k in range(14)]
    cells = [uni(crop(P, g), 0.95) for P, g in inst]
    H = max(c.height for c in cells)
    out = Image.new('L', (sum(c.width + 8 for c in cells), H), 255)
    x = 0
    for c in cells: out.paste(c, (x, (H - c.height) // 2)); x += c.width + 8
    out.save(os.path.join(IMG, 'key', f'{L}.png'), optimize=True)

# segment strips: glyphs laid left to right, letter under each, wrapped at word gaps
F = 1.05; MAXW = 780; ROWH = 90; GA = 64
for P in PAGES:
    for s in SEG[P]:
        words = WRITTEN[(P, s['name'])].split(' ')
        groups, k = [], 0
        for w in words:
            groups.append(list(range(k, k + len(w)))); k += len(w)
        cells = {i: uni(crop(P, g), F) for i, g in enumerate(s['glyphs'])}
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
                    c = cells[i]; t = s['toks'][i]; key = (P, s['name'], i)
                    out.paste(c.convert('RGB'), (x, top + 2 + max(0, (GA - c.height) // 2)))
                    col = ORANGE if key in SLIP else BLUE if key in VARIANT else GREY if not tokletter(t).isalpha() else GREEN
                    d.text((x + c.width / 2, top + GA + 15), label(t), fill=col, font=font, anchor='mm')
                    if key in SLIP: d.line([(x, top + GA + 5), (x + c.width, top + GA + 5)], fill=ORANGE, width=2)
                    x += c.width + 5
                x += 12
        out.save(os.path.join(IMG, 'seg', f'p{P}_{s["name"]}.png'), optimize=True)

# ---------------------------------------------------------------- overlay SVGs
def palette(n):
    return ['#%02x%02x%02x' % tuple(int(255 * v) for v in colorsys.hls_to_rgb((k * 0.618034) % 1, 0.40, 0.75)) for k in range(n)]
LABEL_AT = {('1', 'C2'): (147, 159), ('1', 'R3'): (181, 212),           # hand-placed: crowded corners
            ('2', 'L2'): (147, 128), ('2', 'L3'): (210, 196), ('2', 'L4'): (272, 200), ('2', 'T3'): (178, 152),
            ('2', 'T2'): (122, 88), ('2', 'T4'): (300, 238), ('2', 'L5'): (300, 398), ('2', 'L6'): (378, 455),
            ('2', 'T7'): (360, 418), ('2', 'T8'): (420, 470), ('2', 'R1'): (972, 452), ('2', 'R2'): (1030, 392),
            ('2', 'R3'): (1090, 318), ('2', 'R4'): (1150, 252), ('2', 'R5'): (1212, 198), ('2', 'T8b'): (790, 535),
            ('2', 'T6'): (300, 340), ('2', 'T5'): (300, 285)}
def overlay(P):
    PW, PH = PHOTO[P].size
    segs = SEG[P]; cols = palette(len(segs))
    letters_layer, order_layer, badges = ['<g class="lay-letters">'], ['<g class="lay-order">'], []
    for n, s in enumerate(segs, 1):
        col = cols[n - 1]
        for i, g in enumerate(s['glyphs']):
            x0, y0, x1, y1 = g['box']; t = g['tok']; key = (P, s['name'], i)
            cls = 'slip' if key in SLIP else 'var' if key in VARIANT else 'mark' if not tokletter(t).isalpha() else ''
            note = SLIP.get(key) or VARIANT.get(key)
            tip = f'page {P}, line {n}, glyph {i + 1}: {label(t)}' + (f' ({note})' if note else '')
            letters_layer.append(f'<g class="gl {cls}"><title>{html.escape(tip)}</title>'
                                 f'<rect x="{x0 - 1}" y="{y0 - 1}" width="{x1 - x0 + 2}" height="{y1 - y0 + 2}" rx="2"/>'
                                 f'<text x="{(x0 + x1) / 2:.1f}" y="{(y0 + y1) / 2:.1f}">{html.escape(label(t))}</text></g>')
        xs = [g['box'][0] for g in s['glyphs']] + [g['box'][2] for g in s['glyphs']]
        ys = [g['box'][1] for g in s['glyphs']] + [g['box'][3] for g in s['glyphs']]
        bx0, by0, bx1, by1 = min(xs) - 3, min(ys) - 3, max(xs) + 3, max(ys) + 3
        order_layer.append(f'<rect x="{bx0}" y="{by0}" width="{bx1 - bx0}" height="{by1 - by0}" rx="6" style="fill:{col};stroke:{col}"/>')
        if s['dir'] == 'r':
            order_layer.append(f'<line x1="{bx0 + 5}" y1="{by1 + 3}" x2="{bx1 - 5}" y2="{by1 + 3}" style="stroke:{col}" marker-end="url(#ah{P}_{n})"/>')
            lx, ly = bx0 - 15, (by0 + by1) / 2
        else:
            order_layer.append(f'<line x1="{bx1 + 3}" y1="{by0 + 5}" x2="{bx1 + 3}" y2="{by1 - 5}" style="stroke:{col}" marker-end="url(#ah{P}_{n})"/>')
            lx, ly = (bx0 + bx1) / 2, by0 - 14
        lx, ly = LABEL_AT.get((P, s['name']), (lx, ly))
        badges.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="14" style="fill:{col}"/><text x="{lx:.1f}" y="{ly + 0.5:.1f}">{n}</text>')
    defs = '<defs>' + ''.join(f'<marker id="ah{P}_{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
                              f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for n, c in enumerate(cols, 1)) + '</defs>'
    return '\n'.join([f'<svg class="ov m-letters" viewBox="0 0 {PW} {PH}" xmlns="http://www.w3.org/2000/svg" role="img" '
                      f'aria-label="Page {P} with each glyph boxed and labelled">', defs,
                      f'<image href="page{P}.png" x="0" y="0" width="{PW}" height="{PH}"/>']
                     + letters_layer + ['</g>'] + order_layer + badges + ['</g>', '</svg>'])

# ---------------------------------------------------------------- page pieces
total_glyphs = sum(1 for _, _, _, g in ALLG if tokletter(g['tok']).isalpha())
per_page = {P: sum(1 for s in SEG[P] for t in s['toks'] if tokletter(t).isalpha()) for P in PAGES}
n_star = sum(1 for _, _, _, g in ALLG if g['tok'] == 'T2')
DESC = {
    'A': 'circle with a vertical stroke (Φ)', 'B': 'narrow triangle on a vertical stem', 'C': 'square with a diagonal',
    'D': 'tilde (~)', 'E': 'the digit 4', 'F': 'left arrow with a cross stroke on its shaft', 'G': 'circle, right half filled (◑)',
    'H': 'box crossed by a bar that sticks out (⊟); some drawn with two bars', 'I': 'λ with a long tail (ʎ)', 'K': 'asterisk',
    'L': 'small t', 'M': 'open box with an arch over its right side', 'N': 'the M glyph plus a small x at the end of the arch',
    'O': 'circle, left half filled (◐)', 'P': 'two stacked boxes (日)', 'R': 'A with a vertical stroke through the apex',
    'S': 'Σ joined to an O', 'T': f'downward triangle (▽); {n_star} times drawn as a star', 'U': 'the letter Y',
    'V': 'Ш; later written as an L with two crossbars', 'W': 'downward triangle around an inverted V, small circle on top',
    'X': 'an X with extra crossing strokes (once, in TEXT)', 'J': 'Π joined to a Y (once, in JUST)',
    'Y': 'ʒ joined to an A', 'Z': 'box with a filled bow-tie (once, in REALIZED)'}
assert set(DESC) == set(LETTERS), set(LETTERS) ^ set(DESC)
key_rows = ''.join(
    f'<tr><td class="kl">{L}</td><td><img class="kg" src="data:image/png;base64,{CANON_B64[L]}" alt="glyph for {L}"></td>'
    f'<td>{DESC[L]}</td><td class="num">{COUNT[L]}</td><td><div class="kscroll"><img class="ks" src="img/key/{L}.png" alt="instances of {L}"></div></td></tr>'
    for L in LETTERS)
def seg_rows(P):
    cols = palette(len(SEG[P]))
    return ''.join(
        f'<tr><td class="num"><span class="dot" style="background:{cols[n - 1]}">{n}</span></td>'
        f'<td class="small">{WHERE[(P, s["name"])]}</td>'
        f'<td><div class="scroll"><img src="img/seg/p{P}_{s["name"]}.png" alt="page {P}, line {n}"></div>'
        f'<div class="rd">{READING[(P, s["name"])]}</div></td></tr>'
        for n, s in enumerate(SEG[P], 1))
def full(P):
    t = ' '.join(READING[(P, s['name'])] for s in SEG[P]).replace('‑ ‑', '')
    return t[0].upper() + t[1:]
solver = open(os.path.join(W, 'solver_runs.txt')).read().split('\n')
draft_line = solver[1]
agree = [l for l in solver if l.startswith('letters agreeing')][0].split()[-1]
final_n = [l for l in solver if l.startswith('== all')][0].split(':')[1].split(',')[0].strip()
nO = sum(1 for c in CIRC['circles'] if c['tok'] == 'O'); nG = sum(1 for c in CIRC['circles'] if c['tok'] == 'G')
dark = collections.Counter((c['tok'], c['dark']) for c in CIRC['circles'])
assert dark[('G', 'left')] == 0
CFG = json.dumps({'g': CANON_B64}, separators=(',', ':'))
missing = sorted(set('ABCDEFGHIJKLMNOPQRSTUVWXYZ') - set(LETTERS))
assert missing == ['Q'], missing

CSS = r'''
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--blue:#2563af;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme: dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2618;--blue:#7fb0f0}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1080px;margin:0 auto;padding:0 24px} header{padding-top:28px} main{padding-bottom:80px}
h1{font-size:26px;margin:0 0 4px} h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px} h3{font-size:16px;margin:22px 0 4px} section{margin-top:36px} a{color:var(--accent)} p{margin:6px 0 10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}
.plain{font:17px/1.65 Georgia,"Times New Roman",serif;background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:12px 20px;margin:10px 0}
.plain .pg{display:block;font:600 12px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin-bottom:2px}
.plain p{margin:0 0 12px} .plain p:last-child{margin-bottom:0}
.plain i,.rd i{color:var(--warn);font-style:normal;text-decoration:underline dotted}
.mono{font-family:var(--mono)} .muted{color:var(--muted)} .small{font-size:13px}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px}
th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12.5px;color:var(--muted);font-weight:600}
td.num{text-align:right;font-family:var(--mono)} td.kl{font:700 18px var(--mono);color:var(--good);text-align:center}
img.kg{height:40px;background:#fff;border-radius:4px;padding:2px;display:block}
.kscroll{max-width:460px;overflow-x:auto} img.ks{height:34px;background:#fff;border-radius:4px;display:block}
.scroll{overflow-x:auto;padding:2px 0;max-width:800px} .scroll img{display:block;max-width:100%;height:auto;background:#fff;border-radius:4px}
.rd{font:15px/1.5 Georgia,"Times New Roman",serif;margin:2px 0 2px 4px}
.dot{display:inline-block;width:24px;height:24px;border-radius:50%;color:#fff;font:700 12.5px/24px var(--mono);text-align:center}
.figwrap{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px;margin:10px 0 18px}
.figwrap h3{margin:2px 0 8px}
.ov{width:100%;height:auto;display:block;background:#fff;border-radius:6px}
.ov .gl rect{fill:#fff;fill-opacity:.82;stroke:#1f6f43;stroke-width:1.2}
.ov .gl text{font:700 17px/1 ui-monospace,Menlo,monospace;fill:#1f6f43;text-anchor:middle;dominant-baseline:central;pointer-events:none}
.ov .gl.slip rect{stroke:#c2410c;fill:#fde7d9} .ov .gl.slip text{fill:#c2410c}
.ov .gl.var rect{stroke:#2563af} .ov .gl.var text{fill:#2563af}
.ov .gl.mark text{fill:#666}
.ov .gl:hover rect{fill-opacity:0}  .ov .gl:hover text{opacity:0}
.ov .lay-order rect{fill-opacity:.10;stroke-width:2.2} .ov .lay-order line{stroke-width:3}
.ov .lay-order text{font:700 15px ui-monospace,Menlo,monospace;fill:#fff;text-anchor:middle;dominant-baseline:central}
.ov.m-photo .lay-letters,.ov.m-photo .lay-order,.ov.m-letters .lay-order,.ov.m-order .lay-letters{display:none}
.modes{margin:0 0 10px;font-size:14px;position:sticky;top:0;background:var(--bg);padding:6px 0;z-index:2} .modes label{margin-right:16px;cursor:pointer}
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
document.querySelectorAll('input[name="ovm"]').forEach(r => r.addEventListener('change', () => {
  document.querySelectorAll('svg.ov').forEach(s => s.setAttribute('class', 'ov m-' + r.value)); }));
function enc() {
  const words = $('encIn').value.toUpperCase().replace(/[^A-Z\s]/g, '').split(/\s+/).filter(Boolean);
  $('encOut').innerHTML = words.map(w => '<span class="w">' + [...w].map(ch => C.g[ch] ? img(ch) : `<span class="miss" title="${ch} never appears in the letter, so its glyph is unknown">${ch}</span>`).join('') + '</span>').join('');
}
$('encIn').addEventListener('input', enc); enc();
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

slips_html = '''<h3>Page 1</h3>
<ul class="tight">
<li><b>TAHAT</b> for THAT (top row 1): one A too many.</li>
<li><b>PROMIE</b> for PROMISE (left column 1) and <b>WISED</b> for WISHED (left column 3): a letter left out.</li>
<li><b>STROGNER</b> (top row 4): G and N are written in the wrong order, and a curved mark is drawn under that pair.
    It looks like a proofreader’s “swap these” sign. The E there is squeezed into the R that follows it.</li>
<li>A <b>blacked-out glyph</b> between MADE and TOGETHER (bottom row 1): a correction.</li>
<li><b>RIGHT KNOW</b> for “right now” (right column 2 → bottom row 2).</li>
<li><b>LESSNS N LOVE</b> (right column 3): most likely “lessons and love” with letters left out. The last N has a small
    3-like mark under it that I can’t explain.</li>
</ul>
<h3>Page 2</h3>
<ul class="tight">
<li><b>RESPOSNIBILITIES</b> (top row 3): S and N swapped, with the same curved swap mark as STROGNER on page 1.</li>
<li>Letters left out: <b>FRIEN</b> (the E is drawn inside the N, and there is no D), <b>UNDERSAND</b>, <b>SRRY</b>, <b>YERS</b>,
    <b>BECAUS</b>, <b>FRINSHIPS</b>.</li>
<li><b>BRIGHTYNS</b> (top row 5): the Y glyph stands where the E of “brightens” belongs.</li>
<li><b>HERTH HAPPY</b> (bottom row 2): the R of HEART is drawn over another glyph (probably the A), and a stray H stands before HAPPY.
    The same line has a blacked-out glyph inside MADE.</li>
<li>The Y of MY at the top of right column 5 is drawn over another glyph.</li>
<li>As written, not slips: “U” for “you” in “I HOPE U UNDERSTAND”, “I WILL ALWAYS WILL”, and “LOTS AND RESPONSIBILITIES”.
    The writer’s own comma appears once (“YERS, MONTHS”). “WORK”, the last word of the page, is written below the innermost row, where there was room.</li>
</ul>
<h3>Page 3</h3>
<ul class="tight">
<li>Letters left out: <b>SRRY</b> (the second time; the first SORRY is complete), <b>AR</b> for ARE, <b>YOR</b>, <b>HAN</b>.</li>
<li>A scribbled-over glyph inside CRYING.</li>
</ul>
<p>There are no apostrophes anywhere (IM, DONT, YOURE, WERE for “we’re”). Sentence breaks are a vertical bar in the rows and a horizontal bar
in the columns.</p>'''

ORDER2 = ' → '.join(f'{n} {WHERE[("2", s["name"])].replace(" (outermost)", "").replace(" (innermost)", "")}'
                    for n, s in enumerate(SEG['2'], 1))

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
<h1>“Is this a curse?” A three-page glyph letter
<span class="sub">Posted to r/Cipher by <a href="https://www.reddit.com/user/toffyloffy/">u/toffyloffy</a> as
<a href="https://www.reddit.com/r/Cipher/comments/1y9v1gn/i_need_help_pls/">“I need help pls”</a>:
“does anyone know how to decipher this? or is this even a cipher? baka curse na pala to huhu” (Tagalog: “maybe this is actually a curse”).</span></h1>
<div class="status">Solved, all three pages: it isn’t a curse. It’s a goodbye letter in English to a best friend the writer loves, in a home-made alphabet with one glyph per letter.</div>
</header>
<main>

<section>
<h2>What it says</h2>
<div class="plain">
<p><span class="pg">Page 1</span>{full('1')}</p>
<p><span class="pg">Page 2</span>{full('2')}</p>
<p><span class="pg">Page 3</span>{full('3')}</p>
</div>
<p class="muted small">Punctuation and apostrophes are mine. Letters the writer left out are shown <i>like this</i>.
Page 1 ends “since we were —” with a small drawing, and page 2 carries on “…and I will never stop loving you”.
Page 3 stops after “hold your hand,”: the rest of that page carries no glyphs.</p>
<p class="small">The Reddit post shows page 1 only. A PDF scan of all three pages came later; page 1 in it is the same photo at a higher
resolution. The PDF has white-out patches (iOS Markup stamps) on each page, all outside the glyph frames: inside the empty middle on pages 1 and 2,
and over the open right-hand part of page 3. I worked from the pages as they display and didn’t look under the patches. No glyph of the letter is covered: every frame is complete and the text runs on without a gap.</p>
</section>

<section>
<h2>The pages, glyph by glyph</h2>
<div class="modes"><label><input type="radio" name="ovm" value="letters" checked> letters on the glyphs</label>
<label><input type="radio" name="ovm" value="order"> reading order</label>
<label><input type="radio" name="ovm" value="photo"> photo only</label>
<span class="legend small"><span style="color:var(--good)">green: letter</span><span style="color:var(--warn)">orange: writer’s slip</span><span style="color:var(--blue)">blue: unusual form of a letter</span><span class="muted">hover a box to see the glyph</span></span></div>

<div class="figwrap"><h3>Page 1</h3>{overlay('1')}</div>
<p>On every page the text is written in nested frames around an empty middle: columns down the left, rows across the top, columns down the right,
rows along the bottom. All glyphs stand upright. Columns read top to bottom and rows read left to right. On page 1 the 16 lines alternate between columns and rows:</p>
<ul class="tight">
<li><b>Top-left half, working inward:</b> left column 1 → top row 1 → left column 2 → top row 2 → … → top row 4 → left column 5.</li>
<li><b>Bottom-right half, working outward:</b> right column 1 → bottom row 1 → right column 2 → bottom row 2 → … → bottom row 3 → right column 4.</li>
</ul>
<p>The sentences confirm this order because they run across the jumps: “…will be the | last letter…”, “…a better pers | on…”,
“…memories we’ve | made together…”, “…for you right | now…”, “…lessons and love | that you gave me…”, “…loved you since | we were”.</p>

<div class="figwrap"><h3>Page 2</h3>{overlay('2')}</div>
<p>Page 2 is denser: six left columns, eight top rows, five right columns and five bottom rows, plus “WORK” tucked under the innermost row.
It starts like page 1 (left column 1, top row 1, left column 2, …, left column 4). After that the order is irregular, though the sentences still run
straight across every jump:</p>
<p class="small">{ORDER2}</p>
<p>Some of the joins: “…loving you | as my best friend”, “…call and text | me”, “…we’re | having lots…”, “…wasn’t there for | you, for the reason |
that I am always busy on | my work”, “…always try my | best to make you laugh and make you | happy, because when I realized that I just | made your day”,
“…years, months | and days that you | made my heart happy as well as | my butterflies in | my stomach”, “…you may not | like me as your |
soulmate, I will still be here | as your friend | because that’s how friendships work”.</p>

<div class="figwrap"><h3>Page 3</h3>{overlay('3')}</div>
<p>Page 3 starts the same way as the others (left column 1, top row 1, left column 2, top row 2) and stops after “HAN,” with a comma.</p>
</section>

<section>
<h2>The alphabet</h2>
<p>The three pages hold {total_glyphs} letter glyphs ({per_page['1']} + {per_page['2']} + {per_page['3']}) using {len(LETTERS)} distinct letters.
Each letter has its own glyph, so this is a simple substitution alphabet. Pages 2 and 3 use exactly the page-1 key, plus three letters page 1 lacked:
X (in TEXT), Z (in REALIZED) and J (in JUST). Only Q never appears.</p>
<p>Two glyphs differ only in which half is filled: <span class="mono">◐</span> is O and <span class="mono">◑</span> is G.
I measured all {nO + nG} half-filled circles on the three pages. All {nG} G’s are dark on the right. {dark[('O', 'left')]} of the {nO} O’s are dark on the left;
the other {nO - dark[('O', 'left')]} are filled in almost completely or touch a neighbouring stroke, and by eye they are O-shaped too.
M and N are also nearly the same: N is M with a small extra x.</p>
<table>
<tr><th>letter</th><th>glyph</th><th>description</th><th>count</th><th>instances (up to 14, from all pages)</th></tr>
{key_rows}
</table>
</section>

<section>
<h2>Line by line</h2>
<p class="small muted">Glyphs are cut from the pages in reading order. Columns are laid out horizontally here. Each glyph’s letter is shown under it.
Word gaps are mine, because the writer’s spacing is irregular and the columns have none.</p>
<h3>Page 1</h3>
<table><tr><th>#</th><th>where</th><th>glyphs and reading</th></tr>{seg_rows('1')}</table>
<h3>Page 2</h3>
<table><tr><th>#</th><th>where</th><th>glyphs and reading</th></tr>{seg_rows('2')}</table>
<h3>Page 3</h3>
<table><tr><th>#</th><th>where</th><th>glyphs and reading</th></tr>{seg_rows('3')}</table>
</section>

<section>
<h2>Writer’s slips</h2>
{slips_html}
</section>

<section>
<h2>How it was solved</h2>
<p>For page 1, I transcribed every mark into shape classes without assigning any letters, then ran a simulated-annealing substitution solver scored on English 5-gram
statistics (no word breaks, no cribs). On my first rough transcription it produced readable English straight away. That draft still had M and N in
one class and P and H partly merged, and it took the lines in the wrong order:</p>
<pre class="solver">{html.escape(draft_line)}</pre>
<p>“NADE ME” and “NUCH” showed where the merged M/N class needed splitting. The whole-sentence reading then fixed the order of the 16 lines.</p>
<p>Pages 2 and 3 read directly with the page-1 key. As a check, I gave the solver the finished transcription of all three pages
({final_n}) with every glyph class renamed to an anonymous symbol, so it only knew which glyphs look alike. It agreed with the hand reading on
{float(agree) * 100:.1f}% of the glyphs, including the one-off shapes.</p>
</section>

<section class="tool">
<h3>Write in this alphabet</h3>
<textarea id="encIn" rows="2" spellcheck="false">I will always be here as your friend</textarea>
<div class="glyphs" id="encOut"></div>
<p class="small muted">The glyphs are cut from the letter. Q shows as a dashed box because the letter never uses it.</p>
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
<li>Page 1 ends <b>WE WERE —</b>, then a small drawing: three strokes rising from one point, two with arrow-like tips. It matches no letter
in the alphabet. It looks like a doodle (a little bouquet or a set of arrows). Page 2 carries on with “and I will never stop loving you as my best friend”.</li>
<li>Read in order, the letter is a farewell to a best friend the writer loves: it promises to be the last letter, thanks the reader, apologises for
being busy and absent, and says the writer will stay as a friend even if the feeling isn’t returned. Nothing in it is a curse or a spell.</li>
<li>I didn’t find a published script with these shapes (Φ for A, 4 for E, Y for U, ʒA for Y, ◐/◑ for O/G). It looks like a
home-made or shared friend-group alphabet.</li>
<li>Working files are in <span class="mono">work/</span>: per page, the transcription with reading order (<span class="mono">p1.txt</span>–<span class="mono">p3.txt</span>),
every glyph’s box (<span class="mono">p1_glyphs.json</span>–<span class="mono">p3_glyphs.json</span>, from <span class="mono">seg.py</span>; page 1’s boxes are mapped from the first
transcription of the Reddit copy by <span class="mono">p1_from_reddit.py</span>), the circle check (<span class="mono">check_circles.py</span>)
and the solver runs (<span class="mono">solver_check.py</span>, <span class="mono">solver_runs.txt</span>).</li>
</ul>
</section>
</main>
{TOOL_JS}
</body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w').write(PAGE)
print('wrote index.html;', total_glyphs, 'letters', per_page, '; lines', {P: len(SEG[P]) for P in PAGES})
