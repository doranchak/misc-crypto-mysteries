# Bit statistics of the layer2 payload under orderings: per-phase ones-fraction for periods 7/8, per-channel
import sys, numpy as np
from PIL import Image
A = np.array(Image.open(sys.argv[1])).astype(int)
B = np.array(Image.open(sys.argv[2])).astype(int)
H, W, _ = B.shape
mask = B.min(2) >= 200
rows = [np.nonzero(mask[y])[0] for y in range(H)]
for mode in ('raster', 'bous_abs', 'bous_odd'):
    pts = []
    for y in range(H):
        xs = rows[y]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        if mode == 'bous_odd' and y % 2 == 0: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    pts = pts[:2000]
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    bitsB = (B[ys, xs] & 1).reshape(-1); bitsA = (A[ys, xs] & 1).reshape(-1)
    dif = np.nonzero(bitsA != bitsB)[0]
    N = dif.max() + 1
    print(mode, 'last differing bit index', dif.max(), 'pixel', pts[dif.max() // 3], 'N bits', N, 'N/8', N / 8)
    m = bitsB[:N]
    print('  ones fraction', m.mean().round(3))
    for per in (7, 8):
        print('  period', per, [round(m[k::per].mean(), 2) for k in range(per)])
    print('  per channel ones', [round(m[c::3].mean(), 3) for c in range(3)])
    # also check if any long run of the cover bits equal (gaps) after start
