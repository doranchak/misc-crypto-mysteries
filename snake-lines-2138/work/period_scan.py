# Chi-square of per-phase ones counts for periods 2..48 (payload bits, several orderings)
import sys, numpy as np
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
H, W, _ = B.shape
mask = B.min(2) >= 200
rows = [np.nonzero(mask[y])[0] for y in range(H)]
for mode in ('raster', 'bous_abs'):
    pts = []
    for y in range(69, 112):
        xs = rows[y]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    bits = (B[ys, xs] & 1).reshape(-1)[:4766]
    p0 = bits.mean(); out = []
    for per in range(2, 49):
        chi = 0
        for k in range(per):
            s = bits[k::per]; e = len(s) * p0
            chi += (s.sum() - e) ** 2 / (e * (1 - p0))
        # normalise: chi ~ per-1 dof
        z = (chi - (per - 1)) / np.sqrt(2 * (per - 1))
        out.append((round(z, 1), per))
    out.sort(reverse=True)
    print(mode, out[:8])
