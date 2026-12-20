# Where do the zip/layer2 differences fall along candidate pixel orderings?
import sys, numpy as np
from PIL import Image
A = np.array(Image.open(sys.argv[1])).astype(int)
B = np.array(Image.open(sys.argv[2])).astype(int)
H, W, _ = A.shape
d = (A != B)
for t in (200, 201, 202, 203):
    mask = A.min(2) >= t
    maskB = B.min(2) >= t
    print('t', t, 'mask equal in both images:', (mask == maskB).all(), 'diff px outside mask', (d.any(2) & ~mask).sum())
mask = A.min(2) >= 200
for y in range(69, 112):
    xs = np.nonzero(mask[y])[0]
    dx = np.nonzero(d[y].any(1))[0]
    print(y, 'bright', len(xs), (xs.min(), xs.max()) if len(xs) else None, 'diffpx', len(dx), (dx.min(), dx.max()) if len(dx) else None)
