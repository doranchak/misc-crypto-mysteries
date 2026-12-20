# Is the 24-bit periodicity tied to spatial contiguity (natural texture) or to the stream (hidden raw data)?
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
    L = A[ys, xs] & 1
    n = len(ys)
    # pixel i vs pixel i+8 in stream
    i = np.arange(n - 8)
    contiguous = (ys[i] == ys[i + 8]) & (np.abs(xs[i + 8] - xs[i]) == 8)
    eq = (L[i] == L[i + 8]).all(1)
    print(mode, 'pairs stream-lag-8 px: spatially contiguous n=%d eq=%.3f | not contiguous n=%d eq=%.3f' % (contiguous.sum(), eq[contiguous].mean(), (~contiguous).sum(), eq[~contiguous].mean()))
    # spatial: pixel vs pixel 8 to the right regardless of stream
    sp = mask[ys, np.minimum(xs + 8, W - 1)] & (xs + 8 < W)
    eqs = (L[sp] == (A[ys[sp], xs[sp] + 8] & 1)).all(1)
    print('   spatial (x,x+8) both bright n=%d eq=%.3f' % (sp.sum(), eqs.mean()))
