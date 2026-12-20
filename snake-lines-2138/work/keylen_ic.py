# For layer2 payload variants: per key length, the column index of coincidence (repeating-key XOR detection)
import sys, numpy as np, itertools
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
T = 202
H, W, _ = B.shape
mask = B.min(2) >= T
res = []
for mode in ('raster', 'bous_abs'):
    pts = []
    for y in range(69, 112):
        xs = np.nonzero(mask[y])[0]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    V = B[ys, xs] & 1
    for perm in itertools.permutations(range(3)):
        bits0 = V[:, perm].reshape(-1)[:4712]
        for off in range(8):
            for msb in (True, False):
                b = bits0[off:]; n = len(b) // 8 * 8
                w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
                by = (b[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8)
                for k in range(1, 65):
                    ic = 0; tot = 0
                    for j in range(k):
                        col = by[j::k]; c = np.bincount(col, minlength=256)
                        ic += (c * (c - 1)).sum(); tot += len(col) * (len(col) - 1)
                    res.append((ic / tot * 256, mode, ''.join('RGB'[p] for p in perm), off, msb, k))
res.sort(reverse=True)
for r in res[:15]: print([round(r[0], 2)] + list(r[1:]))
