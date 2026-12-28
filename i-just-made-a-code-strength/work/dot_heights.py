# Fit each dot's centre (x, y) individually against the line model with that dot removed.
import sys, json, numpy as np
from scipy.optimize import minimize
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
sys.path.insert(0, sys.argv[3])
import fit_lines_core as F
fit = json.load(open(sys.argv[4]))
SS = 8
def dotimg(x, y, oy, r=0.7):
    im = Image.new('L', (F.W*SS, F.H*SS), 0); dr = ImageDraw.Draw(im)
    X, Y = x*SS, (y-oy)*SS; R = r*SS
    dr.ellipse([X-R, Y-R, X+R, Y+R], fill=255)
    A = np.array(im).astype(float)/255
    return gaussian_filter(A.reshape(F.H, SS, F.W, SS).mean(axis=(1, 3)), F.blur)
rows = []
for L, items in sorted(F.lines.items()):
    f = fit.get(str(L)); oy = int(np.floor(F.YS[L])) - 3
    Y = f['Y']; xs = f['xs'] if len(f['xs']) == len(items) else [x for _, x in items]
    obs = F.DK[oy:oy+F.H, :F.W]
    for i, (name, x0) in enumerate(items):
        if not name.startswith('.'): continue
        for pos in name[1:]:
            # model without this particular dot
            others = list(items); xo = list(xs)
            rest = name.replace(pos, '', 1)
            if rest == '.': others.pop(i); xo.pop(i)
            else: others[i] = (rest, x0)
            lay = F.render(others, xo, Y, f['dyb'], oy)
            y0 = {'t': Y-0.3, 'm': Y+F.s/2, 'b': Y+F.s+f['dyb']}[pos]
            def loss(v):
                d = dotimg(v[0], v[1], oy)
                A = np.c_[[l.ravel() for l in lay] + [d.ravel()]].T; A1 = np.c_[A, np.ones(len(A))]
                c, *_ = np.linalg.lstsq(A1, obs.ravel(), rcond=None)
                return ((A1@c - obs.ravel())**2).sum()
            best = min((minimize(loss, [xs[i]+dx, y0+dy], method='Nelder-Mead', options={'xatol': 0.02, 'fatol': 1e-5}) for dx in (-0.3, 0.3) for dy in (-0.6, 0, 0.6)), key=lambda r: r.fun)
            rows.append((L, pos, best.x[0], best.x[1]-Y))
            print(f'L{L} {pos} x={best.x[0]:6.2f}  y-Y={best.x[1]-Y:+.2f}')
json.dump(rows, open(sys.argv[5], 'w'))
