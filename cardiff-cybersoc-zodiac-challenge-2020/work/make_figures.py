# Figures: (1) Challenge-2 grid with the X-shaped grille drawn over it;
# (2) overview composite (X grille | Z408 excerpt) used for the README thumbnail.
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
img = sys.argv[1]
g = Image.open(f'{img}/ch2-letter-grid.png').convert('RGB')
a = np.array(g.convert('L')).astype(int)
H, W = a.shape
ink = a < 140
ink[:12, :] = ink[-12:, :] = False; ink[:, :12] = ink[:, -12:] = False
rows = ink.sum(1); cols = ink.sum(0)
def bands(v):
    out = []; inb = False
    for i, x in enumerate(v):
        if x > 0 and not inb: s = i; inb = True
        elif x == 0 and inb: out.append((s, i)); inb = False
    return out
rb = bands(rows); cb = bands(cols)
print('rows', rb, 'cols', cb)
yc = [(a0 + b0) / 2 for a0, b0 in rb]; xc = [(a0 + b0) / 2 for a0, b0 in cb]
assert len(yc) == 7 and len(xc) == 7, (len(yc), len(xc))
S = 3
big = g.resize((W * S, H * S), Image.LANCZOS)
ov = Image.new('RGBA', big.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
r = 17 * S
for i in range(7):
    for (cy, cx) in [(yc[i], xc[i]), (yc[i], xc[6 - i])]:
        d.ellipse((cx * S - r, cy * S - r, cx * S + r, cy * S + r), fill=(214, 40, 40, 70), outline=(190, 20, 20, 255), width=5)
d.line((xc[0] * S, yc[0] * S, xc[6] * S, yc[6] * S), fill=(214, 40, 40, 90), width=10)
d.line((xc[6] * S, yc[0] * S, xc[0] * S, yc[6] * S), fill=(214, 40, 40, 90), width=10)
out = Image.alpha_composite(big.convert('RGBA'), ov).convert('RGB')
out.save(f'{img}/ch2-x-grille.png')
z = Image.open(f'{img}/ch3-symbols.png').convert('RGB')
zh = out.size[1]; zw = int(z.size[0] * zh / z.size[1])
z2 = z.resize((zw, zh), Image.LANCZOS)
comp = Image.new('RGB', (out.size[0] + zw + 30, zh), 'white')
comp.paste(out, (0, 0)); comp.paste(z2, (out.size[0] + 30, 0))
comp.save(f'{img}/overview.png')
print('overview', comp.size)
