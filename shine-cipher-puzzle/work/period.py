# Render the binary triangle map and search for a lattice translation period.
import sys, json
import numpy as np
from PIL import Image, ImageDraw
CELLS, GRID, OUTPNG = sys.argv[1:4]
cells = json.load(open(CELLS)); G = json.load(open(GRID))
y0, h, x0, s = G['y0'], G['h'], G['x0'], G['s']
T = 0.9
state = {(c['a'], c['b'], c['up']): c['med'] > T for c in cells}
amb = [(c['a'], c['b'], c['up'], round(c['med'], 3), c['full']) for c in cells if 0.8 < c['med'] < 0.96]
print('ambiguous', len(amb)); print(amb)
img = Image.new('RGB', (1160, 1170), (40, 40, 40)); d = ImageDraw.Draw(img)
def verts(a, b, up):
    P = [(a, b + 1), (a + 1, b + 1), (a + 1, b)] if up else [(a, b), (a + 1, b), (a, b + 1)]
    return [(x0 + p * s + q * s / 2, y0 + q * h) for p, q in P]
for c in cells:
    col = (230, 230, 230) if c['med'] > T else (60, 60, 60)
    if 0.8 < c['med'] < 0.96: col = (230, 120, 0)
    d.polygon(verts(c['a'], c['b'], c['up']), fill=col, outline=(120, 120, 120))
img.save(OUTPNG)
# period search
best = []
keys = list(state)
for da in range(-30, 31):
    for db in range(0, 29):
        if da == 0 and db == 0: continue
        if db == 0 and da < 0: continue
        agree = tot = 0
        for (a, b, up), v in state.items():
            w = state.get((a + da, b + db, up))
            if w is None: continue
            tot += 1; agree += (v == w)
        if tot > 150:
            best.append((agree / tot, tot, da, db))
best.sort(reverse=True)
for x in best[:15]: print(x)
