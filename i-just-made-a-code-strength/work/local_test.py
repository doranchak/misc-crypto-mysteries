"""Compare transcription hypotheses for a window of one line with the forward model.

A hypothesis is a string of items separated by spaces:  STROKES@x  (glyph cell, strokes from
TLRMCBDU) or  .POS@x  (dot, POS in t/m/b).  Positions are refined (+-0.5 px), the line top Y
(+-0.4) is shared; stroke gains (orthogonal, diagonal) and dot gain are fitted by least squares.
Prints residual SSE and BIC-like score (SSE/sigma^2 + k*log n) for each hypothesis.
"""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.optimize import minimize
a = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
bg = np.median(a); DK = np.clip((bg - a)/bg, 0, 1)
YS = {1: 5.25, 2: 15.6, 3: 26.0, 4: 36.6, 5: 46.9, 6: 57.25, 7: 67.75}
s, w, r, blur, SS = 5.4, 0.6, 0.7, 0.4, 8
DY = {'t': -0.3, 'm': s/2, 'b': s+0.3, 'u': -0.9, 'l': s+0.9, 'v': 0.4, 'c': s-0.3}
L = int(sys.argv[2]); x0, x1 = [float(v) for v in sys.argv[3].split(',')]
Y0 = YS[L]; oy = int(np.floor(Y0)) - 3; H = 13
ox = int(np.floor(x0)); W = int(np.ceil(x1)) - ox
obs = DK[oy:oy+H, ox:ox+W]
def parse(h):
    items = []
    for tok in h.split():
        name, x = tok.split('@'); items.append((name, float(x)))
    return items
def layers(items, xs, Y):
    orth = Image.new('L', (W*SS, H*SS), 0); diag = Image.new('L', (W*SS, H*SS), 0); dots = Image.new('L', (W*SS, H*SS), 0)
    do, dd, dt = ImageDraw.Draw(orth), ImageDraw.Draw(diag), ImageDraw.Draw(dots)
    P = lambda x, y: ((x-ox)*SS, (y-oy)*SS)
    def seg(dr, p, q):
        dr.line([p, q], fill=255, width=int(round(w*SS)))
        for c in (p, q): dr.ellipse([c[0]-w*SS/2, c[1]-w*SS/2, c[0]+w*SS/2, c[1]+w*SS/2], fill=255)
    for (name, _), x in zip(items, xs):
        if name.startswith('.'):
            for pos in name[1:]:
                X, YY = P(x, Y+DY[pos]); R = r*SS
                dt.ellipse([X-R, YY-R, X+R, YY+R], fill=255)
            continue
        for st in name:
            if st == 'T': seg(do, P(x, Y), P(x+s, Y))
            elif st == 'M': seg(do, P(x, Y+s/2), P(x+s, Y+s/2))
            elif st == 'B': seg(do, P(x, Y+s), P(x+s, Y+s))
            elif st == 'L': seg(do, P(x, Y), P(x, Y+s))
            elif st == 'C': seg(do, P(x+s/2, Y), P(x+s/2, Y+s))
            elif st == 'R': seg(do, P(x+s, Y), P(x+s, Y+s))
            elif st == 'D': seg(dd, P(x, Y), P(x+s, Y+s))
            elif st == 'U': seg(dd, P(x, Y+s), P(x+s, Y))
    out = []
    for im in (orth, diag, dots):
        A = np.array(im).astype(float)/255
        A = A.reshape(H, SS, W, SS).mean(axis=(1, 3))
        out.append(gaussian_filter(A, blur).ravel())
    return np.array(out).T
def fit(items):
    nx = len(items)
    def sse(v):
        xs = [it[1] + d for it, d in zip(items, v[:nx])]; Y = Y0 + v[nx]
        A = layers(items, xs, Y); A1 = np.c_[A, np.ones(len(A))]
        c, *_ = np.linalg.lstsq(A1, obs.ravel(), rcond=None)
        c[:3] = np.clip(c[:3], 0, None)
        return ((A1@c - obs.ravel())**2).sum()
    best = None
    for start in (0, -0.25, 0.25):
        v0 = np.r_[np.full(nx, start), 0.0]
        res = minimize(sse, v0, method='Powell', bounds=[(-0.6, 0.6)]*nx + [(-0.4, 0.4)], options={'xtol': 1e-2, 'ftol': 1e-5, 'maxfev': 4000})
        if best is None or res.fun < best.fun: best = res
    return best
n = obs.size; sigma2 = 0.0045
for h in sys.argv[4:]:
    items = parse(h)
    res = fit(items)
    k = sum(len(nm.lstrip('.')) for nm, _ in items)
    print('SSE %.4f  score %.1f   %s   dx=%s' % (res.fun, res.fun/sigma2 + 2.0*k*np.log(n)/2, h, ' '.join('%+.2f' % d for d in res.x[:-1])))
