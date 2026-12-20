"""Draw the report figures: hem overlay on the image, and the level profile with the slot grid."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

S = json.load(open('results/hem_slots.json'))
sil = json.load(open('results/silhouette.json'))
b = {int(k): v for k, v in sil['bottom'].items()}
c, k, step = S['baseline']['c'], S['baseline']['k'], S['baseline']['step']
w, x0 = S['grid']['width'], S['grid']['x0']
D = S['digits']
left = x0 - 16 * w
im = Image.open('src/two-words-bust.png').convert('RGB')
X0, Y0, X1, Y1 = 150, 900, 1050, 1110
sc = 2
crop = im.crop((X0, Y0, X1, Y1)).resize(((X1 - X0) * sc, (Y1 - Y0) * sc), Image.LANCZOS)
dr = ImageDraw.Draw(crop, 'RGBA')
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 26)
    fsm = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 17)
except Exception:
    font = fsm = ImageFont.load_default()
cols = {0: (230, 80, 60, 255), 1: (240, 170, 40, 255), 2: (80, 170, 230, 255), 3: (120, 200, 120, 255)}
# level curves
for lev in range(4):
    pts = [((x - X0) * sc, (c + k * (x - 599.5) ** 2 + lev * step - Y0) * sc) for x in np.arange(left, left + 32 * w + 0.1, 2)]
    dr.line(pts, fill=cols[lev][:3] + (110,), width=2)
for j in range(33):
    xb = left + j * w
    dr.line([((xb - X0) * sc, (1000 - Y0) * sc), ((xb - X0) * sc, (1100 - Y0) * sc)], fill=(255, 255, 255, 90), width=1)
for j in range(32):
    xc = left + (j + 0.5) * w
    d = D[j]
    pad = j < 2 or j >= 30
    txt = str(d)
    tw = dr.textlength(txt, font=font)
    dr.text(((xc - X0) * sc - tw / 2, (1088 - Y0) * sc), txt, fill=(150, 150, 150, 255) if pad else cols[d], font=font)
    yv = c + k * (xc - 599.5) ** 2 + d * step
    dr.ellipse([((xc - X0) * sc - 5, (yv - Y0) * sc - 5), ((xc - X0) * sc + 5, (yv - Y0) * sc + 5)], fill=(150, 150, 150, 255) if pad else cols[d])
for lev in range(4):
    xs = left - 4
    yv = c + k * (xs - 599.5) ** 2 + lev * step
    dr.text(((xs - X0) * sc - 22, (yv - Y0) * sc - 10), str(lev), fill=cols[lev], font=fsm)
crop.save('img/hem_overlay.png', optimize=True)

# level profile plot
xs = np.arange(int(left) + 1, int(left + 32 * w))
Lv = np.array([(b[x] - (c + k * (x - 599.5) ** 2)) / step for x in xs])
fig, ax = plt.subplots(figsize=(13, 3.3))
ax.plot(xs, Lv, color='#222', lw=1.3)
for j in range(33): ax.axvline(left + j * w, color='#c33', alpha=.18, lw=.8)
for j in range(32):
    xc = left + (j + 0.5) * w
    ax.text(xc, 3.75, str(D[j]), ha='center', va='center', fontsize=10, family='monospace',
            color='#999' if (j < 2 or j >= 30) else '#111', fontweight='bold')
    ax.text(xc, -0.75, str(j), ha='center', va='center', fontsize=6.5, color='#777')
ax.set_ylim(4.1, -1.0); ax.set_yticks([0, 1, 2, 3]); ax.set_ylabel('depth below top level\n(in %.1f px steps)' % step, fontsize=9)
ax.set_xlim(left - 5, left + 32 * w + 5); ax.set_xlabel('image x (px); red lines = slot boundaries every %.2f px; slot numbers above, digits below (grey = pad)' % w, fontsize=9)
ax.grid(axis='y', alpha=.35)
plt.tight_layout(); plt.savefig('img/levels.png', dpi=110)
print('ok')
