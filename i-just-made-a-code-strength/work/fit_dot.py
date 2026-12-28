import sys, numpy as np
sys.path.insert(0, sys.argv[1])
from model import load_thumb
from scipy.optimize import minimize
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
D = load_thumb(sys.argv[2])
def rdot(x, y, r, W, H, ox, oy, blur, SS=16):
    im = Image.new('L', (W*SS, H*SS), 0); dr = ImageDraw.Draw(im)
    X, Y = (x-ox)*SS, (y-oy)*SS
    dr.ellipse([X-r*SS, Y-r*SS, X+r*SS, Y+r*SS], fill=255)
    a = np.array(im).astype(float)/255
    a = a.reshape(H, SS, W, SS).mean(axis=(1,3))
    return gaussian_filter(a, blur) if blur > 0 else a
for (x, y) in [(94.5, 4.5), (124.5, 10.5), (52, 41), (102, 72)]:
    ox, oy, W, H = int(x)-3, int(y)-3, 7, 7
    obs = D[oy:oy+H, ox:ox+W]
    def loss(v):
        cx, cy, r, b = v
        if r < 0.2 or b < 0: return 1e9
        p = rdot(cx, cy, r, W, H, ox, oy, b)
        A = np.c_[p.ravel(), np.ones(p.size)]
        c, *_ = np.linalg.lstsq(A, obs.ravel(), rcond=None)
        return ((A@c-obs.ravel())**2).sum()
    r = minimize(loss, [x, y, 0.7, 0.35], method='Nelder-Mead')
    cx, cy, rr, b = r.x
    p = rdot(cx, cy, rr, W, H, ox, oy, b); A = np.c_[p.ravel(), np.ones(p.size)]
    c, *_ = np.linalg.lstsq(A, obs.ravel(), rcond=None)
    print('dot near (%.1f,%.1f): x=%.2f y=%.2f r=%.2f blur=%.2f gain=%.2f off=%.2f loss=%.3f peak=%.2f' % (x, y, cx, cy, rr, b, c[0], c[1], r.fun, obs.max()))
