"""Read the four 15x15 black/white grids out of source/reddit.png.

Each piece is slightly rotated, so its four outer corners are refined by a
local search that maximises darkness along the 16 + 16 grid lines; then each
cell's inner area is averaged (red annotation pixels ignored).
Writes grids.json (piece -> 15 strings of '0'/'1', 1 = black).
"""
import json, sys
import numpy as np
from PIL import Image

N = 15
img = np.array(Image.open('source/reddit.png').convert('RGB')).astype(float)
R, G, B = img[..., 0], img[..., 1], img[..., 2]
red = (R > 150) & (G < 120) & (B < 120)
gray = (R + G + B) / 3.0
darkness = 1 - gray / 255.0
darkness[red] = np.nan

# rough corners (TL, TR, BL, BR) in image pixels, read off enlarged crops
ROUGH = {
    'TL': [(26, 11), (246, 11), (26, 232), (246, 232)],
    'TR': [(253, 9.5), (484, 8), (254, 229), (485, 228)],
    'BL': [(29, 235), (249, 240), (24, 456), (244, 461)],
    'BR': [(262, 235.5), (485, 230.5), (267.5, 456), (491, 450.5)],
}


def mapper(c):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = c
    def f(u, v):
        x = (1 - u) * (1 - v) * x0 + u * (1 - v) * x1 + (1 - u) * v * x2 + u * v * x3
        y = (1 - u) * (1 - v) * y0 + u * (1 - v) * y1 + (1 - u) * v * y2 + u * v * y3
        return x, y
    return f


def sample(x, y):
    xi = np.clip(np.round(x).astype(int), 0, img.shape[1] - 1)
    yi = np.clip(np.round(y).astype(int), 0, img.shape[0] - 1)
    return darkness[yi, xi]


t = np.linspace(0.02, 0.98, 120)


def line_score(c):
    f = mapper(c)
    tot = []
    for i in range(N + 1):
        u = i / N
        x, y = f(np.full_like(t, u), t); tot.append(sample(x, y))
        x, y = f(t, np.full_like(t, u)); tot.append(sample(x, y))
    a = np.concatenate(tot)
    return np.nanmean(a)


def refine(c):
    c = [list(p) for p in c]
    best = line_score(c)
    for step in (2.0, 1.0, 0.5, 0.25):
        improved = True
        while improved:
            improved = False
            for k in range(4):
                for d in range(2):
                    for s in (-step, step):
                        c2 = [p[:] for p in c]
                        c2[k][d] += s
                        sc = line_score(c2)
                        if sc > best + 1e-6:
                            best, c = sc, c2
                            improved = True
    return c, best


def read(c):
    f = mapper(c)
    vals = np.zeros((N, N))
    redfrac = np.zeros((N, N))
    g = np.linspace(0.3, 0.7, 7)
    for r in range(N):
        for q in range(N):
            uu, vv = np.meshgrid((q + g) / N, (r + g) / N)
            x, y = f(uu.ravel(), vv.ravel())
            s = sample(x, y)
            redfrac[r, q] = np.isnan(s).mean()
            vals[r, q] = np.nanmean(s) if not np.all(np.isnan(s)) else np.nan
    return vals, redfrac


out, meta = {}, {}
for name, c in ROUGH.items():
    c2, sc = refine(c)
    vals, rf = read(c2)
    bits = (vals > 0.5).astype(int)
    amb = [(r, q, round(float(vals[r, q]), 2)) for r in range(N) for q in range(N)
           if 0.25 < vals[r, q] < 0.75 or rf[r, q] > 0.5]
    out[name] = [''.join(str(b) for b in row) for row in bits]
    meta[name] = {'corners': [[round(x, 2), round(y, 2)] for x, y in c2], 'line_score': round(sc, 3),
                  'ambiguous': amb}
    print(name, 'line score', round(sc, 3), 'corners', meta[name]['corners'])
    for row in out[name]:
        print('  ' + row.replace('1', '#').replace('0', '.'))
    print('  ambiguous/red-covered cells:', amb)

json.dump({'grids': out, 'meta': meta}, open('grids.json', 'w'), indent=1)
