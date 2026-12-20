# XOR of zip and layer2 LSBs (bright pixels rows 69-110) under orderings; check for text
import sys, numpy as np, itertools
from PIL import Image
A = np.array(Image.open(sys.argv[1])).astype(int)
B = np.array(Image.open(sys.argv[2])).astype(int)
H, W, _ = B.shape
mask = B.min(2) >= 200
rows = [np.nonzero(mask[y])[0] for y in range(H)]
best = []
for mode in ('raster', 'bous_abs', 'bous_odd', 'raster_rl'):
    pts = []
    for y in range(69, 112):
        xs = rows[y]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        if mode == 'bous_odd' and y % 2 == 0: xs = xs[::-1]
        if mode == 'raster_rl': xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    V = (A[ys, xs] ^ B[ys, xs]) & 1
    for perm in itertools.permutations(range(3)):
        bits0 = V[:, perm].reshape(-1)[:4800]
        for off in range(8):
            for msb in (True, False):
                bits = bits0[off:]
                n = len(bits) // 8 * 8
                w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
                by = (bits[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8)
                pr = ((by >= 32) & (by < 127)).mean()
                best.append((round(pr, 3), mode, ''.join('RGB'[p] for p in perm), off, msb, by[:24].tobytes()))
best.sort(key=lambda r: -r[0])
for r in best[:5]: print(r[:5], r[5] if r[0] > 0.8 else '')
print('ones fraction of xor bits', V.mean())
