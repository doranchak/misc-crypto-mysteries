# Fit the triangular lattice (horizontal edges) to the sharp edges of the Shine puzzle image.
import sys, json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
SRC = sys.argv[1]
im = np.asarray(Image.open(SRC)).astype(float)
g = im.sum(2)
gy, gx = np.gradient(g)
mag = np.hypot(gx, gy)
X0, Y0, X1, Y1 = 66, 66, 1096, 1104   # inside frame

def score(y0, h, x0, s):
    # sample along horizontal lines and the two slanted families
    tot = 0; n = 0
    ys = np.arange(-2, 32) * h + y0
    # horizontal
    xs = np.arange(X0, X1, 2.0)
    for y in ys:
        if Y0 < y < Y1:
            v = map_coordinates(mag, [np.full_like(xs, y), xs], order=1)
            tot += v.sum(); n += len(v)
    # slanted lines: through vertices x = x0 + j*s at y=y0, direction (±s/2, h)
    t = np.arange(Y0, Y1, 2.0)
    for sign in (1, -1):
        for j in range(-40, 70):
            xx = x0 + j * s + sign * (t - y0) / h * (s / 2)
            m = (xx > X0) & (xx < X1)
            if m.sum() == 0: continue
            v = map_coordinates(mag, [t[m], xx[m]], order=1)
            tot += v.sum(); n += m.sum()
    return tot / n

best = None
for h in np.arange(37.5, 38.0, 0.02):
    for y0 in np.arange(73.0, 75.5, 0.25):
        sc = score(y0, h, 0, 2*h/np.sqrt(3))
        if best is None or sc > best[0]: best = (sc, y0, h)
print('y fit', best)
_, y0, h = best
s = 2*h/np.sqrt(3)
bx = max(((score(y0, h, x0, s), x0) for x0 in np.arange(0, s, 0.25)))
print('x fit', bx, 's', s)
x0 = bx[1]
# refine s independently
bs = max(((score(y0, h, x0, ss), ss) for ss in np.arange(s-0.4, s+0.4, 0.02)))
print('s refine', bs)
bx2 = max(((score(y0, h, x0b, bs[1]), x0b) for x0b in np.arange(x0-1.5, x0+1.5, 0.1)))
print('x refine', bx2)
json.dump(dict(y0=float(y0), h=float(h), x0=float(bx2[1]), s=float(bs[1])), open(sys.argv[2], 'w'), indent=1)
