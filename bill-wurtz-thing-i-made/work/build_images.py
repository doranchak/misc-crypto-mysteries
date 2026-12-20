"""Cut the web images for the report from src/thing-i-made.png:
img/sheet.jpg (overview), img/regions.jpg (labelled overview), img/line_*.jpg,
img/g_*.png (one clean sample per glyph), img/scribbles.jpg, img/blackout_enh.jpg.
Also writes results/layout.json (glyph boxes in % of the sheet, sizes).
Run from the report folder: python3.11 work/build_images.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / 'img'; IMG.mkdir(exist_ok=True)
T = json.load(open(ROOT / 'results/transcription.json'))
src = Image.open(ROOT / 'src/thing-i-made.png').convert('RGB')
W0, H0 = src.size

# 1. overview image for the visualizer
SW = 1600
sheet = src.resize((SW, round(H0 * SW / W0)), Image.LANCZOS)
sheet.save(IMG / 'sheet.jpg', quality=84)

# 2. labelled overview (no plaintext)
REGIONS = [  # label, box in full-res px
    ('1 speech bubble', (640, 440, 1420, 820)),
    ('2 left lines', (580, 1200, 1240, 1545)),
    ('3 caption', (1740, 1620, 2740, 1900)),
    ('4 "Created by"', (2800, 1170, 3420, 1540)),
    ('5 turned word', (3760, 360, 4060, 940)),
    ('6 crossed out', (500, 1640, 1130, 2210)),
    ('7 clues', (2820, 1610, 3680, 1910)),
]
reg = sheet.copy(); d = ImageDraw.Draw(reg)
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 26)
except OSError:
    font = ImageFont.load_default()
k = SW / W0
for lab, (a, b, c, e) in REGIONS:
    bx = [round(v * k) for v in (a, b, c, e)]
    d.rectangle(bx, outline=(200, 30, 30), width=4)
    tw = d.textlength(lab, font=font)
    lx = min(bx[0], SW - tw - 14)
    d.rectangle([lx, bx[1] - 32, lx + tw + 12, bx[1]], fill=(200, 30, 30))
    d.text((lx + 6, bx[1] - 30), lab, fill='white', font=font)
reg.save(IMG / 'regions.jpg', quality=84)


def clean(crop, lo_p=2, hi_p=65):
    """grey photo crop -> black ink on white paper"""
    a = np.asarray(crop.convert('L')).astype(float)
    lo, hi = np.percentile(a, lo_p), np.percentile(a, hi_p)
    a = np.clip((a - lo) / max(hi - lo, 1) , 0, 1) ** 1.4 * 255
    return Image.fromarray(a.astype('uint8'))


# 3. one image per line (the turned word is turned back to read left to right)
layout = {'sheet': {'w': sheet.size[0], 'h': sheet.size[1]}, 'lines': {}, 'glyphs': {}}
for L in T['lines']:
    gl = [g for w in L['words'] for g in w]
    x0 = min(g['box'][0] for g in gl) - 22; y0 = min(g['box'][1] for g in gl) - 8
    x1 = max(g['box'][2] for g in gl) + 22; y1 = max(g['box'][3] for g in gl) + 6
    c = src.crop((x0, y0, x1, y1))
    c = clean(c, 1, 70).convert('RGB') if L['id'] == 'E1' else c
    # paint paper colour outside this line's own glyph boxes (hides bits of neighbouring lines)
    paper = tuple(int(v) for v in np.median(np.asarray(c).reshape(-1, 3), axis=0))
    keep = Image.new('L', c.size, 0); kd = ImageDraw.Draw(keep)
    for g in gl:
        a, b, cc, e = g['box']
        kd.rectangle([a - x0 - 6, b - y0 - 6, cc - x0 + 6, e - y0 + 6], fill=255)
    c = Image.composite(c, Image.new('RGB', c.size, paper), keep)
    if L['rotated']:
        c = c.rotate(90, expand=True)
    hgt = 64
    c = c.resize((round(c.size[0] * hgt / c.size[1]), hgt), Image.LANCZOS)
    c.save(IMG / f"line_{L['id']}.jpg", quality=88)
    layout['lines'][L['id']] = {'w': c.size[0], 'h': c.size[1]}

# 4. clean glyph samples for the key table and the encoder
SAMPLE = {'L': ('B1', 0), 'plus': ('L2', 2), 'gam': ('L2', 0), 'del': ('L1', 1), 'three': ('L3', 0),
          'zero': ('L3', 1), 'F': ('L3', 2), 'odot': ('L1', 2), 'two': ('L2', 1), 'four': ('L2', 7),
          'N': ('L3', 6), 'pi': ('L3', 7), 'phi': ('L1', 4)}
EXTRA = {'L': ('E1', 0), 'four': ('B2', 5)}  # second form shown in the key table
lines = {L['id']: [g for w in L['words'] for g in w] for L in T['lines']}


def glyph_img(lid, i, name):
    b = lines[lid][i]['box']
    pad = 10
    c = src.crop((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad))
    c = clean(c, 1, 70) if lid == 'E1' else clean(c)
    keep = Image.new('L', c.size, 0)  # keep only this glyph's own box
    ImageDraw.Draw(keep).rectangle([pad - 3, pad - 3, c.size[0] - pad + 3, c.size[1] - pad + 3], fill=255)
    c = Image.composite(c, Image.new('L', c.size, 255), keep)
    if lid == 'E1':
        c = c.rotate(90, expand=True, fillcolor=255)
    hgt = 56
    c = c.resize((max(8, round(c.size[0] * hgt / c.size[1])), hgt), Image.LANCZOS)
    c.save(IMG / name)
    return c.size


for cls, (lid, i) in SAMPLE.items():
    layout['glyphs'][cls] = dict(zip(('w', 'h'), glyph_img(lid, i, f'g_{cls}.png')))
for cls, (lid, i) in EXTRA.items():
    layout['glyphs'][cls + '_2'] = dict(zip(('w', 'h'), glyph_img(lid, i, f'g_{cls}_2.png')))

# 5. crossed-out area and contrast-stretched blackout box
src.crop((500, 1640, 1130, 2210)).resize((420, 380), Image.LANCZOS).save(IMG / 'scribbles.jpg', quality=86)
b = (1893, 1735, 2201, 1880)
a = np.asarray(src.crop(b).convert('L')).astype(float)
lo, hi = np.percentile(a, 1), np.percentile(a, 60)
enh = Image.fromarray(np.clip((a - lo) / (hi - lo) * 255, 0, 255).astype('uint8'))
enh.resize((616, 290), Image.LANCZOS).save(IMG / 'blackout_enh.jpg', quality=88)
src.crop(b).resize((616, 290), Image.LANCZOS).save(IMG / 'blackout.jpg', quality=88)

# glyph boxes as % of the sheet, for the overlay visualizer
boxes = []
for L in T['lines']:
    for wi, w in enumerate(L['words']):
        for g in w:
            x0, y0, x1, y1 = g['box']
            boxes.append({'line': L['id'], 'word': wi, 'cls': g['cls'],
                          'l': round(100 * x0 / W0, 3), 't': round(100 * y0 / H0, 3),
                          'w': round(100 * (x1 - x0) / W0, 3), 'h': round(100 * (y1 - y0) / H0, 3)})
layout['boxes'] = boxes
json.dump(layout, open(ROOT / 'results/layout.json', 'w'), indent=1)
print('images written:', len(list(IMG.iterdir())), 'boxes:', len(boxes))
