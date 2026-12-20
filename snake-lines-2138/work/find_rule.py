# Search the bright-pixel selection rule that makes the zip payload's 24-bit periodic segments phase-consistent
import sys, numpy as np, collections
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
H, W, _ = X.shape
Lpil = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
M7 = X & 254
meas = {'min': X.min(2), 'max': X.max(2), 'mean': X.mean(2), 'L': Lpil, 'lum': 0.299*X[:,:,0]+0.587*X[:,:,1]+0.114*X[:,:,2],
        'R': X[:,:,0], 'G': X[:,:,1], 'B': X[:,:,2], 'min7': M7.min(2), 'mean7': M7.mean(2), 'lum7': 0.299*M7[:,:,0]+0.587*M7[:,:,1]+0.114*M7[:,:,2], 'max7': M7.max(2)}
def score(bits, P=24):
    eq = (bits[P:] == bits[:-P]); segs = []; i = 0
    while i < len(eq):
        if eq[i]:
            j = i
            while j < len(eq) and eq[j]: j += 1
            if j - i >= 2 * P: segs.append((i, j + P))
            i = j
        else: i += 1
    if not segs: return 0, 0, None
    c = collections.Counter(s % P for s, e in segs)
    ph, k = c.most_common(1)[0]
    return k / len(segs), len(segs), ph
res = []
NB = 12000
for nm, F in meas.items():
    for t in range(120, 252, 2):
        for op in ('>', '>='):
            m = (F > t) if op == '>' else (F >= t)
            pts_y = []; pts_x = []
            for y in range(H):
                xs = np.nonzero(m[y])[0]
                pts_y.extend([y] * len(xs)); pts_x.extend(xs.tolist())
                if len(pts_y) * 3 > NB: break
            ys = np.array(pts_y); xs = np.array(pts_x)
            bits = (X[ys, xs] & 1).reshape(-1)[:NB]
            f, n, ph = score(bits)
            res.append((round(f, 3), n, ph, nm, op, t))
res = [r for r in res if r[1] >= 20]; res.sort(reverse=True)
for r in res[:15]: print(r)
