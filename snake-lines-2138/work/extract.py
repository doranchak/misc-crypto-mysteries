# Try LSB extraction over bright pixels with several orders/thresholds; print readable-prefix score only
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
H, W, _ = X.shape

def order(mask, boustro, start_right=False):
    pts = []
    for y in range(H):
        xs = np.nonzero(mask[y])[0]
        rev = (y % 2 == 1) if boustro else False
        if start_right: rev = not rev
        if rev: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    return pts

def bits_to_bytes(bits, msb=True):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for k in range(8):
            b = bits[i + k]
            v |= b << (7 - k if msb else k)
        out.append(v)
    return bytes(out)

def score(bs):
    n = 0
    for c in bs:
        if 32 <= c < 127 or c in (9, 10, 13): n += 1
        else: break
    return n

measures = {'mean': X.mean(2), 'min': X.min(2), 'max': X.max(2), 'R': X[:, :, 0], 'lum': 0.299*X[:,:,0]+0.587*X[:,:,1]+0.114*X[:,:,2]}
res = []
for mname, M in measures.items():
    for t in (128, 150, 180, 200, 201, 220):
        for op in ('>=', '>'):
            mask = (M >= t) if op == '>=' else (M > t)
            for boustro in (False, True):
                for sr in (False, True):
                    pts = order(mask, boustro, sr)
                    ys = np.array([p[0] for p in pts[:40000]]); xs = np.array([p[1] for p in pts[:40000]])
                    for chs in ('RGB', 'R', 'G', 'B', 'BGR'):
                        idx = {'R': 0, 'G': 1, 'B': 2}
                        cols = [idx[c] for c in chs]
                        bits = (X[ys, xs][:, cols] & 1).reshape(-1)
                        for msb in (True, False):
                            bs = bits_to_bytes(list(bits[:4000]), msb)
                            s = score(bs)
                            res.append((s, mname, op, t, boustro, sr, chs, msb, bs[:60]))
res.sort(key=lambda r: -r[0])
for r in res[:15]:
    print(r[:8], r[8] if r[0] >= 8 else '')
