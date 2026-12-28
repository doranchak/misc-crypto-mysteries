# Classify every triangle of the lattice as raised (lit plate) or background (shadowed).
# The colour gradient is a function of x+y; the frame gives the unshadowed reference.
import sys, json
import numpy as np
from PIL import Image
SRC, GRID, OUT = sys.argv[1:4]
im = np.asarray(Image.open(SRC)).astype(float)
H, W, _ = im.shape
G = json.load(open(GRID)); y0, h, x0, s = G['y0'], G['h'], G['x0'], G['s']
yy, xx = np.mgrid[0:H, 0:W]
frame = (xx < 60) | (xx > 1102) | (yy < 60) | (yy > 1110)
d = (xx + yy)
ref = np.zeros((d.max() + 1, 3)); cnt = np.zeros(d.max() + 1)
np.add.at(ref, d[frame], im[frame]); np.add.at(cnt, d[frame], 1)
good = cnt > 0
for c in range(3):
    ref[:, c] = np.interp(np.arange(len(ref)), np.where(good)[0], ref[good, c] / cnt[good])
model = ref[d]
lum = lambda a: a @ np.array([0.299, 0.587, 0.114])
ratio = lum(im) / np.maximum(lum(model), 1)
Image.fromarray(np.clip(ratio * 200, 0, 255).astype(np.uint8)).save(OUT.replace('.json', '_ratio.png'))

# triangles: row k between y0+k*h and y0+(k+1)*h ; index j ; up/down
cells = []
X0, Y0, X1, Y1 = 64, 64, 1098, 1106
for k in range(-2, 30):
    ya, yb = y0 + k * h, y0 + (k + 1) * h
    for j in range(-30, 60):
        for up in (1, 0):
            # vertices
            off = x0 + (k % 2) * (s / 2) if False else None
            # vertex x on line y: x0 + j*s + (y-y0)/h * s/2 (along + slant); use lattice coords
            # lattice: point (a,b) -> x = x0 + a*s + b*s/2, y = y0 + b*h
            b = k
            if up:   # apex on top line: vertices (a,b+1)?  define up-triangle with base on bottom line
                P = [(j, b + 1), (j + 1, b + 1), (j + 1, b)]
            else:
                P = [(j, b), (j + 1, b), (j, b + 1)]
            V = np.array([(x0 + a * s + bb * s / 2, y0 + bb * h) for a, bb in P])
            c = V.mean(0)
            if not (X0 + 2 < c[0] < X1 - 2 and Y0 + 2 < c[1] < Y1 - 2):
                continue
            # interior sample: shrink toward centroid
            Vi = c + (V - c) * 0.6
            # rasterize
            xmn, ymn = np.floor(Vi.min(0)).astype(int); xmx, ymx = np.ceil(Vi.max(0)).astype(int)
            px, py = np.meshgrid(np.arange(xmn, xmx + 1), np.arange(ymn, ymx + 1))
            def side(p, q):
                return (q[0] - p[0]) * (py - p[1]) - (q[1] - p[1]) * (px - p[0])
            s1, s2, s3 = side(Vi[0], Vi[1]), side(Vi[1], Vi[2]), side(Vi[2], Vi[0])
            inside = ((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))
            pxs, pys = px[inside], py[inside]
            ok = (pxs > X0) & (pxs < X1) & (pys > Y0) & (pys < Y1)
            if ok.sum() < 20:
                continue
            r = ratio[pys[ok], pxs[ok]]
            cells.append(dict(a=j, b=b, up=up, cx=float(c[0]), cy=float(c[1]), med=float(np.median(r)),
                              std=float(r.std()), mn=float(r.min()), full=bool(ok.all())))
json.dump(cells, open(OUT, 'w'))
m = np.array([c['med'] for c in cells]); sd = np.array([c['std'] for c in cells])
print(len(cells))
hist, edges = np.histogram(m, bins=40, range=(0.3, 1.3))
for hh, e in zip(hist, edges): print(f'{e:.3f} {hh} ' + '#' * (hh // 4))
