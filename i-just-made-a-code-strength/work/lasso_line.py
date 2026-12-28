"""Sparse deconvolution of each thumbnail line with lattice-constrained atoms (positive LASSO).

Per line: top row Y (fitted), cell side s.  Atom families:
  T/M/B : horizontal stroke of length s at y = Y, Y+s/2, Y+s
  V     : vertical stroke Y..Y+s;  D: '\\' ; U: '/'
  P<k>  : dot at y = Y + k*0.25*s/2 offsets (top/mid/bottom +-)
x is free on a 0.25 px grid.  Coefficients of neighbouring x are merged into atoms.
"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from sklearn.linear_model import Lasso
sys.path.insert(0, sys.argv[1])
from model import load_thumb
D = load_thumb(sys.argv[2]); OUT = sys.argv[3]
alpha = float(sys.argv[4]) if len(sys.argv) > 4 else 2e-4
s, w, r, blur, SS = 5.4, 0.6, 0.7, 0.35, 8
YS = [5.25, 15.6, 26.0, 36.6, 46.9, 57.25, 67.75]
DOTY = {'Pt-': -0.6, 'Pt': 0.0, 'Pm': s/2, 'Pb': s, 'Pb+': s+0.6}
def render(typ, x, y, oy, H, W=140):
    im = Image.new('L', (W*SS, H*SS), 0); dr = ImageDraw.Draw(im)
    X, Y = x*SS, (y-oy)*SS; S = s*SS
    def seg(p, q):
        dr.line([p, q], fill=255, width=int(round(w*SS)))
        for c in (p, q): dr.ellipse([c[0]-w*SS/2, c[1]-w*SS/2, c[0]+w*SS/2, c[1]+w*SS/2], fill=255)
    if typ == 'T': seg((X, Y), (X+S, Y))
    elif typ == 'M': seg((X, Y+S/2), (X+S, Y+S/2))
    elif typ == 'B': seg((X, Y+S), (X+S, Y+S))
    elif typ == 'V': seg((X, Y), (X, Y+S))
    elif typ == 'D': seg((X, Y), (X+S, Y+S))
    elif typ == 'U': seg((X, Y+S), (X+S, Y))
    else:
        yy = Y + DOTY[typ]*SS; rr = r*SS
        dr.ellipse([X-rr, yy-rr, X+rr, yy+rr], fill=255)
    a = np.array(im).astype(float)/255
    a = a.reshape(H, SS, W, SS).mean(axis=(1, 3))
    return gaussian_filter(a, blur)
TYPES = ['T','M','B','V','D','U'] + list(DOTY)
result = {}
for li, Y in enumerate(YS):
    oy = int(np.floor(Y)) - 3; H = 13
    obs = D[oy:oy+H, :]
    cols, keys = [], []
    for typ in TYPES:
        for fx in (0, 0.25, 0.5, 0.75):
            base = render(typ, 8+fx, Y, oy, H, W=30)   # atom rendered near x=8
            # shift copies along x by integer steps (exact, since phase handled)
            for ix in range(-6, 132):
                x = ix + fx
                img = np.zeros((H, 140))
                lo = ix - 8                          # shift amount
                src0, src1 = max(0, -lo), min(30, 140-lo)
                if src1 <= src0: continue
                img[:, lo+src0:lo+src1] = base[:, src0:src1]
                if img.sum() < 0.3: continue
                cols.append(img.ravel()); keys.append((typ, x))
    A = np.array(cols).T
    m = Lasso(alpha=alpha, positive=True, fit_intercept=True, max_iter=20000)
    m.fit(A, obs.ravel())
    c = m.coef_
    # merge neighbouring coefficients per type
    atoms = []
    for typ in TYPES:
        idx = [i for i, k in enumerate(keys) if k[0] == typ and c[i] > 1e-3]
        idx.sort(key=lambda i: keys[i][1])
        group = []
        def flush(g):
            if not g: return
            tot = sum(c[i] for i in g); xm = sum(c[i]*keys[i][1] for i in g)/tot
            atoms.append({'t': typ, 'x': round(float(xm), 2), 'y': Y, 'c': round(float(tot), 2)})
        for i in idx:
            if group and keys[i][1] - keys[group[-1]][1] > 0.6:
                flush(group); group = []
            group.append(i)
        flush(group)
    atoms = [a for a in atoms if a['c'] >= 0.15]
    atoms.sort(key=lambda a: a['x'])
    resid = obs.ravel() - m.predict(A)
    print('line', li+1, 'atoms', len(atoms), 'resid %.3f of %.3f' % ((resid**2).sum(), ((obs-obs.mean())**2).sum()), flush=True)
    result[li+1] = atoms
json.dump(result, open(OUT, 'w'), indent=0)
