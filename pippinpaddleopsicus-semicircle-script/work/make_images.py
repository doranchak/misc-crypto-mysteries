"""Make web images + overlay label geometry for the report.

Run: /opt/homebrew/bin/python3.11 -I work/make_images.py   (from the report folder)
Writes img/photo.jpg, img/fig_<WORD>.jpg, img/fig_<WORD>_ink.png and results/geometry.json.
"""
import json, math, os, sys
from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import data  # noqa: E402

SRC = os.path.join(ROOT, 'src', 'original_gv4u4wu3otlc1.jpeg')
IMG = os.path.join(ROOT, 'img')
RES = os.path.join(ROOT, 'results')
os.makedirs(IMG, exist_ok=True)
os.makedirs(RES, exist_ok=True)

full = Image.open(SRC).convert('RGB')
FW, FH = full.size  # 2822 x 2328
WEB_W = 1600
web_scale = WEB_W / FW
full.resize((WEB_W, round(FH * web_scale)), Image.LANCZOS).save(os.path.join(IMG, 'photo.jpg'), quality=86)


def crop_to_full(word, p):
    """crop coordinate -> full-resolution coordinate"""
    box, side = data.CROPS[word]
    if side is None:  # LAST: grid crop at (388,1552), scale 2
        return (388 + p[0] / 2.0, 1552 + p[1] / 2.0)
    bx = [int(v * data.F) for v in box]
    w, h = bx[2] - bx[0], bx[3] - bx[1]
    s = side / max(w, h)
    return (bx[0] + p[0] / s, bx[1] + p[1] / s)


def label_point(a, b, side, frac=0.55):
    """point inside the semicircle on diameter a-b; side 'LR' (lower-right) or 'UL'"""
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    r = math.hypot(b[0] - a[0], b[1] - a[1]) / 2
    ux, uy = (b[0] - a[0]) / (2 * r), (b[1] - a[1]) / (2 * r)  # towards upper-right
    nx, ny = -uy, ux  # rotate +90deg in image coords -> lower-right normal
    if side == 'UL':
        nx, ny = -nx, -ny
    return (cx + nx * r * frac, cy + ny * r * frac)


geom = []
for word, row, semis in data.FIGURES:
    key = 'LAST' if word == 'SESQUIPEDALIANISM' else word
    LL, J, T = (crop_to_full(key, p) for p in data.AXES[key])
    labels = []
    for slot, letter, marks, note in semis:
        if slot == 'loop':
            continue
        circ = slot[:2]
        side = slot[3:]
        a, b = (LL, J) if circ == 'LL' else (J, T)
        x, y = label_point(a, b, side)
        labels.append({'slot': slot, 'letter': letter, 'marks': marks, 'note': note,
                       'x': round(x * web_scale, 1), 'y': round(y * web_scale, 1)})
    for letter, p in data.LOOPS.get(key, []):
        x, y = crop_to_full(key, p)
        sm = [s for s in semis if s[0] == 'loop' and s[1] == letter]
        marks, note = (sm[0][2], sm[0][3]) if sm else ('', '')
        labels.append({'slot': 'loop', 'letter': letter, 'marks': marks, 'note': note,
                       'x': round(x * web_scale, 1), 'y': round(y * web_scale, 1)})
    # figure crop for the report
    box, side = data.CROPS[key]
    bx = [int(v * data.F) for v in box]
    c = full.crop(bx)
    c = ImageEnhance.Contrast(c).enhance(1.5)
    s = 520 / max(c.size)
    c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS).save(os.path.join(IMG, f'fig_{key}.jpg'), quality=88)
    geom.append({'word': word, 'key': key, 'row': row,
                 'axis_web': [[round(v * web_scale, 1) for v in P] for P in (LL, J, T)],
                 'box_web': [round(v * web_scale, 1) for v in bx], 'labels': labels})

with open(os.path.join(RES, 'geometry.json'), 'w') as fh:
    json.dump({'web_size': [WEB_W, round(FH * web_scale)], 'figures': geom}, fh, indent=1)
print('figures', len(geom), 'web', WEB_W, round(FH * web_scale))
