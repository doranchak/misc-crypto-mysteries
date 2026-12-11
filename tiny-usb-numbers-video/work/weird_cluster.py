import sys, cv2, numpy as np, pickle
sys.path.insert(0, 'work')
from weird_lib import *
V = sys.argv[1]
cap = cv2.VideoCapture(V); crops = []
for t in [5, 20, 60, 120, 170]:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
    ink = inkmap(fr)
    for a, b in bands(ink):
        band = ink[a - 2:b + 2]; col = (band > 40).sum(axis=0) > 0; xs = np.where(col)[0]
        if len(xs) == 0: continue
        s = xs[0]; p = xs[0]; rr = []
        for x in xs[1:]:
            if x - p > 1: rr.append((s, p + 1)); s = x
            p = x
        rr.append((s, p + 1))
        for x0, x1 in rr: crops.append(band[:, x0:x1].copy())
def vec(c):
    w = c.shape[1]; gw = 30 if w >= 35 else (14 if w >= 18 else 8)
    v = cv2.resize(c, (gw, 16), interpolation=cv2.INTER_AREA).ravel().astype(np.float32)
    v -= v.mean(); n = np.linalg.norm(v); return v / n if n else v
ws = np.array([c.shape[1] for c in crops]); print('n', len(crops), 'width hist', np.bincount(ws)[:60])
res = {}
for wide in (0, 1, 2):
    cls = lambda w: 0 if w < 18 else (1 if w < 35 else 2)
    idx = [i for i, c in enumerate(crops) if cls(c.shape[1]) == wide]
    X = np.stack([vec(crops[i]) for i in idx])
    k = [3, 8, 6][wide]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 1e-3)
    _, lab, cen = cv2.kmeans(X, k, None, crit, 5, cv2.KMEANS_PP_CENTERS)
    for c in range(k):
        mem = [idx[j] for j in range(len(idx)) if lab[j] == c]
        res[(wide, c)] = mem
# montage: one row per cluster, 12 exemplars
rows = []
for key, mem in res.items():
    tiles = []
    for i in mem[:12]:
        c = crops[i]; t = np.zeros((24, 60), np.float32); h, w = c.shape; t[:min(24, h), :min(60, w)] = c[:24, :60]; tiles.append(t)
    while len(tiles) < 12: tiles.append(np.zeros((24, 60), np.float32))
    row = np.hstack(tiles); lbl = np.zeros((24, 80), np.uint8)
    cv2.putText(lbl, '%d-%d n%d' % (key[0], key[1], len(mem)), (2, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.4, 255, 1)
    lbl = lbl.astype(np.float32) / 1.5
    rows.append(np.hstack([lbl, row]))
m = np.vstack(rows); m = cv2.resize(np.clip(255 - m * 1.5, 0, 255).astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
cv2.imwrite(sys.argv[2], m)
pickle.dump(dict(crops=crops, clusters=res), open(sys.argv[3], 'wb'))
