# Payload (layer2 region) under orderings x channel permutations x bit orders x per-pixel bit grouping
import sys, numpy as np, itertools
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
H, W, _ = B.shape
T = int(sys.argv[2]) if len(sys.argv) > 2 else 200
mask = B.min(2) >= T
rows = [np.nonzero(mask[y])[0] for y in range(H)]
NPIX = 1600
res = []
for mode in ('raster', 'bous_abs', 'bous_odd', 'raster_rl'):
    pts = []
    for y in range(H):
        xs = rows[y]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        if mode == 'bous_odd' and y % 2 == 0: xs = xs[::-1]
        if mode == 'raster_rl': xs = xs[::-1]
        pts.extend((y, x) for x in xs)
        if len(pts) > NPIX: break
    pts = pts[:NPIX]
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    V = B[ys, xs] & 1
    for perm in itertools.permutations(range(3)):
        bits = V[:, perm].reshape(-1)[:4760]
        for msb in (True, False):
            n = len(bits) // 8 * 8
            w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
            by = (bits[:n].reshape(-1, 8) * w).sum(1)
            pr = ((by >= 32) & (by < 127)).mean()
            ph = [bits[k::8].mean() for k in range(8)]
            res.append((pr, min(ph), max(ph), mode, ''.join('RGB'[p] for p in perm), msb))
res.sort(reverse=True)
for r in res[:8]: print([round(v, 3) if isinstance(v, float) else v for v in r])
