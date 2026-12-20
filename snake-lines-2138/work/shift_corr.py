# Is the payload a shifted copy of cover LSBs? correlate payload stream with the cover stream at offsets
import sys, numpy as np
from PIL import Image
A = np.array(Image.open(sys.argv[1])).astype(int)
B = np.array(Image.open(sys.argv[2])).astype(int)
H, W, _ = B.shape
mask = A.min(2) >= 200
rows = [np.nonzero(mask[y])[0] for y in range(H)]
for mode in ('raster', 'bous_abs'):
    pts = []
    for y in range(H):
        xs = rows[y]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    a = (A[ys, xs] & 1).reshape(-1).astype(float); b = (B[ys, xs] & 1).reshape(-1).astype(float)
    pay = b[:4766] - b[:4766].mean()
    best = []
    for off in range(-0, len(a) - 4766, 1):
        seg = a[off:off + 4766]; seg = seg - seg.mean()
        c = (pay * seg).sum() / np.sqrt((pay ** 2).sum() * (seg ** 2).sum() + 1e-9)
        best.append((c, off))
    best.sort(reverse=True)
    print(mode, [(round(c, 3), o) for c, o in best[:6]])
