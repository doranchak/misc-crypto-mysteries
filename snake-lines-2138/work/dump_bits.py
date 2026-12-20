# Dump first bytes of LSB stream (bright pixels min>=T, given order) for an image
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
T = int(sys.argv[2]); mode = sys.argv[3]; chs = sys.argv[4]; msb = sys.argv[5] == 'msb'
H, W, _ = X.shape
mask = X.min(2) >= T
pts = []
first = None
for y in range(H):
    xs = np.nonzero(mask[y])[0]
    if len(xs) and first is None: first = y
    if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
    if mode == 'bous_rel' and first is not None and (y - first) % 2 == 1: xs = xs[::-1]
    pts.extend((y, x) for x in xs)
ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
cols = ['RGB'.index(c) for c in chs]
bits = (X[ys, xs][:, cols] & 1).reshape(-1)
n = len(bits) // 8 * 8
b8 = bits[:n].reshape(-1, 8)
w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
by = (b8 * w).sum(1).astype(np.uint8).tobytes()
open(sys.argv[6], 'wb').write(by)
print(len(pts), 'pixels', len(by), 'bytes')
print(by[:96].hex(' '))
