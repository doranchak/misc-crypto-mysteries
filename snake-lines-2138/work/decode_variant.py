# Decode one specific variant of the layer2 payload and print it
import sys, numpy as np
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
T, mode, chs, inv, off, msb, nbits = int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), sys.argv[7] == 'msb', int(sys.argv[8])
H, W, _ = B.shape
mask = B.min(2) >= T
pts = []
for y in range(H):
    xs = np.nonzero(mask[y])[0]
    if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
    pts.extend((y, x) for x in xs)
    if len(pts) * 3 > nbits + 64: break
ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
cols = ['RGB'.index(c) for c in chs]
bits = ((B[ys, xs][:, cols] & 1).reshape(-1) ^ inv)[off:nbits]
n = len(bits) // 8 * 8
w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
by = (bits[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8).tobytes()
print(repr(by[:400]))
print(by.decode('utf-8', 'replace')[:400])
