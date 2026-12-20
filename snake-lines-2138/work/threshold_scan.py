# Stream lag-8-pixel equality (non-contiguous pairs) vs selection rule, zip image rows 111-277
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
y0, y1 = int(sys.argv[2]), int(sys.argv[3])
H, W, _ = X.shape
Lp = np.array(Image.open(sys.argv[1]).convert('L')).astype(int)
meas = {'min': X.min(2), 'mean': X.mean(2), 'max': X.max(2), 'L': Lp, 'sum': X.sum(2) / 3.0}
for nm, F in meas.items():
    row = []
    for t in list(range(150, 251, 10)) + [195, 198, 199, 200, 201, 202, 203, 205]:
        m = F >= t
        pts_y, pts_x = [], []
        for y in range(y0, y1):
            xs = np.nonzero(m[y])[0]; pts_y.extend([y] * len(xs)); pts_x.extend(xs.tolist())
        ys = np.array(pts_y); xs = np.array(pts_x)
        L = X[ys, xs] & 1
        i = np.arange(len(ys) - 8)
        nc = ~((ys[i] == ys[i + 8]) & (xs[i + 8] - xs[i] == 8))
        eq = (L[i] == L[i + 8]).all(1)
        row.append(f'{t}:{eq[nc].mean():.3f}')
    print(nm, ' '.join(row))
