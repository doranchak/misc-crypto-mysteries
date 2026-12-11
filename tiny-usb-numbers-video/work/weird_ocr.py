"""OCR of OP's r/Weird video (v.redd.it/vltdtbtpavo51): cluster-centroid glyph classifier + grammar parse."""
import sys, cv2, numpy as np, pickle, json
sys.path.insert(0, 'work')
from weird_lib import *
# glyph-cluster centroids (k-means on 4,112 glyph crops from 5 frames, clusters labelled by eye; see weird_cluster.py)
C = {}
for e in json.load(open(sys.argv[1])):
    C.setdefault(e['wc'], []).append((e['label'], np.array(e['centroid'], np.float32)))
def cls(w): return 0 if w < 18 else (1 if w < 35 else 2)
def vec(c):
    w = c.shape[1]; gw = 30 if w >= 35 else (14 if w >= 18 else 8)
    v = cv2.resize(c, (gw, 16), interpolation=cv2.INTER_AREA).ravel().astype(np.float32)
    v -= v.mean(); n = np.linalg.norm(v); return v / n if n else v
CM = {wc: (np.stack([m for _, m in L]), [l for l, _ in L]) for wc, L in C.items()}
def parse(d):
    out = []; i = 0
    while i < len(d):
        c = d[i]; nx = d[i + 1] if i + 1 < len(d) else ''
        if c == '1' and nx in '37' and nx: out.append(c + nx); i += 2
        elif c == '2' and nx in '0246' and nx: out.append(c + nx); i += 2
        else: out.append(c); i += 1
    return out
cap = cv2.VideoCapture(sys.argv[2]); step = int(sys.argv[4]); frames = []; i = -1
while True:
    ok, fr = cap.read(); i += 1
    if not ok: break
    if i % step: continue
    ink = inkmap(fr); items = []
    for a, b in bands(ink):
        band = ink[a - 2:b + 2]; col = (band > 40).sum(axis=0) > 0; xs = np.where(col)[0]
        if len(xs) == 0: continue
        s = xs[0]; p = xs[0]; rr = []
        for x in xs[1:]:
            if x - p > 1: rr.append((s, p + 1)); s = x
            p = x
        rr.append((s, p + 1))
        digs = ''; mins = 1.0
        for x0, x1 in rr:
            c = band[:, x0:x1]; wc = cls(c.shape[1]); v = vec(c); M, L = CM[wc]
            sc = M @ v; j = int(np.argmax(sc)); digs += L[j]; mins = min(mins, float(sc[j]))
        items.append(dict(y=int(a), t='L', d=' '.join(parse(digs)), ms=round(mins, 3), x0=int(rr[0][0]), x1=int(rr[-1][1])))
    frames.append(dict(i=i, items=items))
json.dump(frames, open(sys.argv[3], 'w'))
print('frames', len(frames))
