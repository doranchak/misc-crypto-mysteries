# Fine scan of selection rules (on LSB-cleared values too) for the zip payload periodicity
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
y0, y1 = int(sys.argv[2]), int(sys.argv[3])
H, W, _ = X.shape
M = X & 254
meas = {'min': X.min(2), 'mean': X.mean(2), 'max': X.max(2), 'lum': 0.299*X[:,:,0]+0.587*X[:,:,1]+0.114*X[:,:,2],
        'min7': M.min(2), 'mean7': M.mean(2), 'max7': M.max(2), 'lum7': 0.299*M[:,:,0]+0.587*M[:,:,1]+0.114*M[:,:,2]}
res = []
for nm, F in meas.items():
    for t in np.arange(196, 212, 0.5):
        for op in ('>', '>='):
            m = (F > t) if op == '>' else (F >= t)
            pts_y, pts_x = [], []
            for y in range(y0, y1):
                xs = np.nonzero(m[y])[0]; pts_y.extend([y] * len(xs)); pts_x.extend(xs.tolist())
            ys = np.array(pts_y); xs = np.array(pts_x)
            L = X[ys, xs] & 1
            i = np.arange(len(ys) - 8)
            eq = (L[i] == L[i + 8]).all(1)
            res.append((round(eq.mean(), 4), nm, op, float(t), len(ys)))
res.sort(reverse=True)
for r in res[:15]: print(r)
