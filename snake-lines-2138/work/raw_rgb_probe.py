# Treat the LSB stream (bright pixels, raster) as raw bytes; find triplet alignment and row width of a hidden raw image
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
mode = sys.argv[2]
H, W, _ = X.shape
mask = X.min(2) >= 200
pts = []
for y in range(H):
    xs = np.nonzero(mask[y])[0]
    if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
    pts.extend((y, x) for x in xs)
ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
bits = (X[ys, xs] & 1).reshape(-1)
np.save(sys.argv[3], bits)
print('total bits', len(bits))
for msb in (True,):
    for off in range(8):
        b = bits[off:]; n = len(b) // 8 * 8
        w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
        by = (b[:n].reshape(-1, 8) * w).sum(1)
        seg = by[:3600]
        # triplet repeat rate per alignment
        rates = []
        for a in range(3):
            t = seg[a:a + (len(seg) - a) // 3 * 3].reshape(-1, 3)
            rates.append(round((t[1:] == t[:-1]).all(1).mean(), 3))
        print('bit offset', off, 'triplet repeat rate by byte alignment', rates)
