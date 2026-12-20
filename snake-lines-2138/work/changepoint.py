# Change point in the bright-pixel LSB stream (zip image) between natural (top) and random-looking (lower) statistics
import sys, numpy as np
from PIL import Image
A = np.array(Image.open(sys.argv[1])).astype(int)
y0, y1 = int(sys.argv[2]), int(sys.argv[3])
H, W, _ = A.shape
mask = A.min(2) >= 200
for mode in ('raster', 'bous_abs'):
    pts = []
    for y in range(y0, y1):
        xs = np.nonzero(mask[y])[0]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    v = A[ys, xs]
    bits = (v & 1).reshape(-1).astype(float)
    # feature: bit equals bit 24 earlier (natural texture -> high agreement)
    agree = np.r_[np.full(24, np.nan), (bits[24:] == bits[:-24]).astype(float)]
    best = None
    n = len(bits)
    for c in range(300, n - 300, 3):
        l1 = 0
        for arr in (bits, agree[24:]):
            pass
        p1 = bits[:c].mean(); p2 = bits[c:].mean()
        ll = (bits[:c] * np.log(p1) + (1 - bits[:c]) * np.log(1 - p1)).sum() + (bits[c:] * np.log(p2) + (1 - bits[c:]) * np.log(1 - p2)).sum()
        a1 = np.nanmean(agree[24:c]); a2 = np.nanmean(agree[c:])
        g1 = agree[24:c]; g2 = agree[c:]
        ll += (g1 * np.log(a1) + (1 - g1) * np.log(1 - a1)).sum() + (g2 * np.log(a2) + (1 - g2) * np.log(1 - a2)).sum()
        if best is None or ll > best[0]: best = (ll, c, p1, p2, a1, a2)
    ll, c, p1, p2, a1, a2 = best
    print(mode, 'change at bit', c, 'pixel', (ys[c // 3], xs[c // 3]), 'ones %.3f -> %.3f' % (p1, p2), 'agree24 %.3f -> %.3f' % (a1, a2))
