# Sliding-window stats of the LSB stream (bright pixels, given order): ones fraction and lag-24 autocorrelation
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
mode = sys.argv[2]; win = int(sys.argv[3]); y0, y1 = int(sys.argv[4]), int(sys.argv[5])
H, W, _ = X.shape
mask = X.min(2) >= 200
pts = []
for y in range(y0, y1):
    xs = np.nonzero(mask[y])[0]
    if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
    pts.extend((y, x) for x in xs)
ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
bits = (X[ys, xs] & 1).reshape(-1)
for i in range(0, len(bits) - win + 1, win):
    b = bits[i:i + win]; s = 2.0 * b - 1; s -= s.mean()
    ac = lambda k: (s[:-k] * s[k:]).mean() / (s.var() + 1e-9)
    print(f'bit {i:6d} row {ys[i // 3]:4d}  ones {b.mean():.3f}  ac1 {ac(1):+.3f} ac3 {ac(3):+.3f} ac8 {ac(8):+.3f} ac24 {ac(24):+.3f}')
