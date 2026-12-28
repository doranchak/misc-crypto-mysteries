# Measure the sharpness of every lattice edge, then group triangles into regions bounded by sharp edges.
import sys, json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
SRC, GRID, OUT = sys.argv[1:4]
im = np.asarray(Image.open(SRC)).astype(float)
lum = im @ np.array([0.299, 0.587, 0.114])
G = json.load(open(GRID)); y0, h, x0, s = G['y0'], G['h'], G['x0'], G['s']
X0, Y0, X1, Y1 = 64, 64, 1098, 1106
P = lambda p, q: np.array([x0 + p * s + q * s / 2, y0 + q * h])

def tri_verts(a, b, up):
    return [(a, b + 1), (a + 1, b + 1), (a + 1, b)] if up else [(a, b), (a + 1, b), (a, b + 1)]

def centroid(a, b, up):
    return np.mean([P(*v) for v in tri_verts(a, b, up)], 0)

def inside(pt, m=1):
    return X0 + m < pt[0] < X1 - m and Y0 + m < pt[1] < Y1 - m

# enumerate triangles whose centroid is inside
tris = [(a, b, up) for b in range(-2, 30) for a in range(-30, 60) for up in (1, 0) if inside(centroid(a, b, up), 4)]
T = set(tris)
# edges: (up tri, down tri, endpoints)
edges = []
for (a, b, up) in tris:
    if not up: continue
    for nb, e in [((a, b + 1, 0), ((a, b + 1), (a + 1, b + 1))),
                  ((a, b, 0), ((a, b + 1), (a + 1, b))),
                  ((a + 1, b, 0), ((a + 1, b + 1), (a + 1, b)))]:
        if nb in T:
            edges.append(((a, b, 1), nb, e))
res = []
for t1, t2, (u, v) in edges:
    A, B = P(*u), P(*v)
    d = (B - A) / np.linalg.norm(B - A); n = np.array([-d[1], d[0]])
    c1 = centroid(*t1)
    if np.dot(c1 - A, n) < 0: n = -n      # n points into t1 (the up triangle)
    ts = np.linspace(0.15, 0.85, 25)
    offs = np.array([-7, -5, -3.5, -2, -1, 1, 2, 3.5, 5, 7])
    pts = A[None, None, :] + (B - A)[None, None, :] * ts[:, None, None] + n[None, None, :] * offs[None, :, None]
    ok = (pts[..., 0] > X0 + 1) & (pts[..., 0] < X1 - 1) & (pts[..., 1] > Y0 + 1) & (pts[..., 1] < Y1 - 1)
    rows_ok = ok.all(1)
    if rows_ok.sum() < 6:
        continue
    pts = pts[rows_ok]
    vals = map_coordinates(lum, [pts[..., 1].ravel(), pts[..., 0].ravel()], order=1).reshape(pts.shape[:2])
    prof = np.median(vals, 0)
    step = prof[6] - prof[3]            # +2 vs -2  (positive => t1 side brighter)
    inner = prof[5] - prof[4]           # +1 vs -1
    soft = (abs(prof[7] - prof[6]) + abs(prof[3] - prof[2])) / 2
    res.append(dict(t1=t1, t2=t2, step=float(step), inner=float(inner), soft=float(soft),
                    prof=[round(float(x), 1) for x in prof]))
json.dump(dict(tris=tris, edges=res), open(OUT, 'w'))
st = np.array([abs(r['step']) for r in res]); sf = np.array([r['soft'] for r in res])
sharp = st - 2 * sf
print(len(tris), 'tris', len(res), 'edges')
hist, e = np.histogram(sharp, bins=30, range=(-20, 100))
for hh, ee in zip(hist, e): print(f'{ee:6.1f} {hh:4d} ' + '#' * (hh // 8))
