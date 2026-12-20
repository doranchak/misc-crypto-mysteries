# Learned-PSF model of the hidden QR.  Hi-res (U x) lightness image = light patch minus dark modules
# (axis-aligned grid x0,y0,sx,sy).  Observed = off + (hires (*) K) area-averaged by U.  K is a free
# (2h+1)^2 kernel at hi-res, fitted by ridge LS; module darkness d (function modules fixed, others in [0,1])
# fitted by bounded LS.  Alternate.  Usage: qrfit6.py image.png out.json qrlib_dir x0 y0 sx sy
import sys, json
sys.path.insert(0, sys.argv[3])
from PIL import Image
import numpy as np
from scipy.optimize import lsq_linear
from scipy.signal import fftconvolve
from qrlib import function_map

a = np.array(Image.open(sys.argv[1]))[..., 0].astype(float)
x0, y0, sx, sy = map(float, sys.argv[4:8])
N = 25; U = 4; h = 14              # kernel half-size in hi-res px (3.5 px)
R0, R1, C0, C1 = 172, 256, 438, 518
obs = a[R0:R1, C0:C1]
Hh, Wh = (R1 - R0) * U, (C1 - C0) * U
yc = R0 + (np.arange(Hh) + 0.5) / U
xc = C0 + (np.arange(Wh) + 0.5) / U
known, kval, f1, f2 = function_map(2)
free = ~known
fi, fj = np.nonzero(free)


def coverage(lo, step, n, coords):
    """fraction of each hi-res sample inside module k (hard edges, samples are points)"""
    k = np.floor((coords - lo) / step).astype(int)
    m = np.zeros((len(coords), n))
    ok = (k >= 0) & (k < n)
    m[np.arange(len(coords))[ok], k[ok]] = 1
    return m


My = coverage(y0, sy, N, yc); Mx = coverage(x0, sx, N, xc)
patch = np.outer((yc >= 178) & (yc < 250), (xc >= 445) & (xc < 512)).astype(float)


def hires(d):
    return patch - My @ d @ Mx.T


def down(img):
    return img.reshape(R1 - R0, U, C1 - C0, U).mean(axis=(1, 3))


RAD = np.arange(0, 4.01, 0.5)          # radial kernel knots (px)
_yy, _xx = np.mgrid[-h:h + 1, -h:h + 1] / U
_rr = np.hypot(_yy, _xx)
BASIS = [np.clip(1 - np.abs(_rr - r0) / 0.5, 0, 1) for r0 in RAD]   # hat functions in radius


def kernel_from(c):
    return sum(ci * b for ci, b in zip(c, BASIS))


def fit_kernel(d, lam=0.0):
    L = hires(d)
    cols = [down(fftconvolve(L, b, mode='same')).ravel() for b in BASIS]
    A = np.stack(cols + [np.ones(obs.size)], 1)
    sol = np.linalg.lstsq(A, obs.ravel(), rcond=None)[0]
    return kernel_from(sol[:-1]), sol[-1]


def fit_modules(K, off):
    base = down(fftconvolve(patch - My @ np.where(known, kval, 0) @ Mx.T, K, mode='same'))
    cols = []
    for i, j in zip(fi, fj):
        m = np.outer(My[:, i], Mx[:, j])
        cols.append(-down(fftconvolve(m, K, mode='same')).ravel())
    A = np.stack(cols, 1)
    r = lsq_linear(A, (obs - off - base).ravel(), bounds=(0, 1), method='bvls', max_iter=300)
    d = np.where(known, kval, 0).astype(float)
    d[fi, fj] = r.x
    rms = np.sqrt(np.mean((A @ r.x - (obs - off - base).ravel()) ** 2))
    return d, rms


if __name__ == '__main__':
    init = json.load(open(sys.argv[2].replace('.json', '_init.json'))) if False else None
    d = np.where(known, kval, 0.5).astype(float)
    for it in range(4):
        K, off = fit_kernel(d)
        d, rms = fit_modules(K, off)
        print('iter', it, 'rms %.4f' % rms, 'kernel sum %.3f' % K.sum(), flush=True)
    json.dump({'geom': [x0, y0, sx, sy], 'rms': rms, 'off': off, 'K': K.tolist(), 'soft_dark': d.tolist()}, open(sys.argv[2], 'w'))
    for i in range(N):
        print(''.join(('##' if d[i, j] > 0.5 else ('++' if d[i, j] > 0.3 else '  ')) if free[i, j] else ('[]' if kval[i, j] else '..') for j in range(N)))
