# Autocorrelation of payload bits for lags 1..64 under orderings; also bias by segment
import sys, numpy as np
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
H, W, _ = B.shape
mask = B.min(2) >= 200
rows = [np.nonzero(mask[y])[0] for y in range(H)]
for mode in ('raster', 'bous_abs', 'bous_odd'):
    pts = []
    for y in range(69, 111):
        xs = rows[y]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        if mode == 'bous_odd' and y % 2 == 0: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    bits = (B[ys, xs] & 1).reshape(-1)[:4766]
    s = 2 * bits - 1.0; s -= s.mean()
    ac = [(s[:-k] * s[k:]).mean() / s.var() for k in range(1, 65)]
    top = sorted(range(64), key=lambda k: -abs(ac[k]))[:8]
    print(mode, 'top lags', [(k + 1, round(ac[k], 3)) for k in top], 'noise ~', round(1 / np.sqrt(len(s)), 3))
    print('  bias by 600-bit segment', [round(bits[i:i + 600].mean(), 2) for i in range(0, 4766, 600)])
    print('  first 240 bits', ''.join(map(str, bits[:240])))
