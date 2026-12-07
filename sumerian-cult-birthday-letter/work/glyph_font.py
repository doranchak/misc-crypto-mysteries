"""Cut clean glyph images (ink on transparent) from the exemplar boxes in exemplars.py.
Keeps connected ink components whose centre lies inside the box; writes images/font/<name>.png
and a check sheet."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exemplars import EX, SRC
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'font')
os.makedirs(OUT, exist_ok=True)
im = Image.open(SRC).convert('RGB')
g = np.array(im.convert('L')).astype(int)
cells = []
for k, (x0, x1, yc, src) in EX.items():
    if k.startswith('?э'): continue
    X0, X1, Y0, Y1 = x0 - 30, x1 + 30, yc - 85, yc + 75
    sub = g[Y0:Y1, X0:X1]
    ink = sub < 150
    lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
    keep = np.zeros_like(ink)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        cy = (sl[0].start + sl[0].stop) / 2; cx = (sl[1].start + sl[1].stop) / 2
        size = (lab[sl] == i).sum()
        if size < 25: continue
        if x0 - X0 <= cx <= x1 - X0 and 20 <= cy <= (Y1 - Y0) - 15:
            keep |= (lab == i)
    ys, xs = np.nonzero(keep)
    if not len(ys):
        print('empty', k); continue
    a, b, c, d = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    # top/bottom relative to the line centre so glyphs keep their baseline position
    top = min(a, 85 - 55); bot = max(b, 85 + 50)
    rgba = np.zeros((bot - top, d - c + 8, 4), np.uint8)
    m = keep[top:bot, c:d]
    alpha = np.clip((175 - sub[top:bot, c:d]) * 3, 0, 255) * m
    rgba[:, 4:4 + (d - c), 0] = 40; rgba[:, 4:4 + (d - c), 1] = 25; rgba[:, 4:4 + (d - c), 2] = 20
    rgba[:, 4:4 + (d - c), 3] = alpha
    gi = Image.fromarray(rgba, 'RGBA')
    name = 'unknown' if k == '?U' else 'u%04x' % ord(k)
    gi.save(os.path.join(OUT, name + '.png'))
    cells.append((k, gi))
if len(sys.argv) > 1:
    W = sum(c.width + 14 for _, c in cells); H = max(c.height for _, c in cells) + 24
    sheet = Image.new('RGB', (min(W, 2400), H * ((W // 2400) + 1)), 'white')
    d = ImageDraw.Draw(sheet); x = 0; y = 0
    for k, c in cells:
        if x + c.width > 2400: x = 0; y += H
        sheet.paste(c, (x, y + 20), c); d.text((x + 2, y + 2), k, fill='red'); x += c.width + 14
    sheet.save(sys.argv[1])
print(len(cells), 'glyphs')
