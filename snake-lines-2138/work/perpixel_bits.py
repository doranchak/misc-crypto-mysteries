# One bit per pixel candidates: XOR / majority / single channel; check printable text under offsets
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
    L = B[ys, xs] & 1
    cands = {'xor': L[:, 0] ^ L[:, 1] ^ L[:, 2], 'maj': (L.sum(1) >= 2).astype(int), 'and': L.min(1), 'or': L.max(1)}
    for nm, bits in cands.items():
        best = 0
        for off in range(8):
            for msb in (True, False):
                b = bits[off:]; n = len(b) // 8 * 8
                w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
                by = (b[:n].reshape(-1, 8) * w).sum(1)
                pr = ((by >= 32) & (by < 127)).mean()
                best = max(best, pr)
        print(mode, nm, 'ones', bits.mean().round(3), 'best printable', round(best, 3))
