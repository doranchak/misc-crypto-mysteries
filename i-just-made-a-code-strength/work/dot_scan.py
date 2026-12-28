# Detect dots: peak darkness at a site minus mean darkness on a ring (r=1.6) -> suppresses strokes.
import sys, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
a = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
bg = np.median(a); D = np.clip((bg - a)/bg, 0, 1)
YS = {1: 5.25, 2: 15.6, 3: 26.0, 4: 36.6, 5: 46.9, 6: 57.25, 7: 67.75}
s = 5.4
def samp(xs, ys): return map_coordinates(D, [np.array(ys)-0.5, np.array(xs)-0.5], order=1)
ang = np.linspace(0, 2*np.pi, 16, endpoint=False)
def score(x, y):
    c = max(samp([x+dx], [y+dy])[0] for dx in (-0.25, 0, 0.25) for dy in (-0.25, 0, 0.25))
    ring = samp(x + 1.7*np.cos(ang), y + 1.7*np.sin(ang))
    # strokes pass through the ring in 2 opposite places: use the 4th-highest ring value
    return c - np.sort(ring)[-5], c
for L in range(1, 8):
    Y = YS[L]; found = []
    for name, yy in (('t', Y-0.3), ('m', Y+s/2), ('b', Y+s+0.2)):
        best = []
        xs = np.arange(3, 137, 0.25)
        sc = [score(x, y) for x in xs for y in (yy-0.4, yy, yy+0.4)]
        sc = np.array([max(sc[3*i:3*i+3]) for i in range(len(xs))], dtype=object)
        vals = np.array([v[0] for v in sc]); cs = np.array([v[1] for v in sc])
        for i in range(len(xs)):
            if vals[i] > 0.28 and vals[i] == vals[max(0,i-5):i+6].max():
                found.append((xs[i], name, vals[i], cs[i]))
    found.sort()
    print(f'L{L}: ' + '  '.join(f'{n}@{x:.1f}({v:.2f}/{c:.2f})' for x, n, v, c in found))
