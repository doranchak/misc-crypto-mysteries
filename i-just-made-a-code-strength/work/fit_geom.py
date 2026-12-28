# Fit cell position + geometry for a few unambiguous glyphs.
import sys, numpy as np
sys.path.insert(0, sys.argv[1])
from model import load_thumb, render
from scipy.optimize import minimize
D = load_thumb(sys.argv[2])
cases = [  # (label, approx x, approx y, elements)
    ('L4c0 L', 5, 36, ['L','B']),
    ('L4c1 X', 11.5, 36, ['D','U']),
    ('L2c0 A', 5, 15, ['T','L','R','M']),
    ('L2c3 /', 25, 15, ['U']),
    ('L2c4 \\', 32, 15, ['D']),
    ('L1c0 tri', 5, 5, ['T','L','U']),
    ('L3c6 box', 46, 26, ['T','R','B']),
]
for lab, x, y, el in cases:
    ox, oy, W, H = int(x)-3, int(y)-3, 13, 12
    obs = D[oy:oy+H, ox:ox+W]
    def loss(v):
        cx, cy, s, w = v
        if s < 3 or w < 0.2: return 1e9
        pred = render([(cx, cy, e) for e in el], W, H, ox, oy, {'s': s, 'w': w, 'r': 0.6, 'blur': 0.35})
        A = np.c_[pred.ravel(), np.ones(pred.size)]
        coef, res, *_ = np.linalg.lstsq(A, obs.ravel(), rcond=None)
        return ((A@coef - obs.ravel())**2).sum()
    best = None
    for dx in np.arange(-1, 1.01, 0.5):
        for dy in np.arange(-1, 1.01, 0.5):
            r = minimize(loss, [x+dx, y+dy, 5.5, 0.6], method='Nelder-Mead', options={'xatol':1e-3,'fatol':1e-6,'maxiter':2000})
            if best is None or r.fun < best.fun: best = r
    print(lab, 'x=%.2f y=%.2f s=%.2f w=%.2f  loss=%.3f' % (*best.x, best.fun))
