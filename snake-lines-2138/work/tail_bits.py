# Print the last bits of the payload region in candidate orders (look for delimiters / headers)
import sys, numpy as np
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
A = np.array(Image.open(sys.argv[2])).astype(int)
H, W, _ = B.shape
mask = B.min(2) >= 200
for mode in ('raster', 'bous_abs'):
    pts = []
    for y in range(69, 113):
        xs = np.nonzero(mask[y])[0]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    b = (B[ys, xs] & 1).reshape(-1); a = (A[ys, xs] & 1).reshape(-1)
    last = np.nonzero(a != b)[0].max()
    print(mode, 'last diff bit', last)
    print('  stego bits', last - 120, '..', last + 30, ':', ''.join(map(str, b[last - 120:last + 1])), '|', ''.join(map(str, b[last + 1:last + 31])))
    print('  cover bits same span          :', ''.join(map(str, a[last - 120:last + 1])), '|', ''.join(map(str, a[last + 1:last + 31])))
    print('  first 64 stego bits', ''.join(map(str, b[:64])))
