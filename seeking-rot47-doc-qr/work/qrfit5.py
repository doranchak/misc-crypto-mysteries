# Constrained soft fit of the hidden QR (version 2) in the Google-Doc image.
# lightness image = light patch rectangle minus dark modules (function modules fixed to known values,
# format+data modules continuous in [0,1]); kernel (1+amp)G(s1)-amp G(s2) separable; pixel area average.
# Geometry and kernel optimised with Nelder-Mead on the bounded-least-squares residual.
# Usage: python qrfit5.py image.png out.json qrlib_dir [x0 y0 sx sy]
import sys, json
sys.path.insert(0, sys.argv[3])
from PIL import Image
import numpy as np
from scipy.special import erf
from scipy.optimize import minimize, lsq_linear
from qrlib import function_map

VER = 2; N = 25
a = np.array(Image.open(sys.argv[1]))[..., 0].astype(float)
R0, R1, C0, C1 = 172, 256, 438, 518
obs = a[R0:R1, C0:C1]
RECT = (445, 512, 178, 250)
S = 12
known, kval, f1, f2 = function_map(VER)
free = ~known
fi, fj = np.nonzero(free)


def boxes(lo, hi, edges, s1, amp, s2):
    xs = lo + (np.arange((hi - lo) * S) + 0.5) / S
    def bb(s):
        cdf = 0.5 * (1 + erf((xs[:, None] - np.asarray(edges)[None, :]) / (np.sqrt(2) * s)))
        return cdf[:, :-1] - cdf[:, 1:]
    m = bb(s1)
    if amp:
        m = (1 + amp) * m - amp * bb(s2)
    return m.reshape(hi - lo, S, -1).mean(axis=1)


def solve(p, ret=False):
    x0, y0, sx, sy, s1, amp, s2 = p
    if s1 < 0.15 or s2 <= s1 or amp < 0 or amp > 3:
        return 1e9
    Fx = boxes(C0, C1, x0 + sx * np.arange(N + 1), s1, amp, s2)
    Fy = boxes(R0, R1, y0 + sy * np.arange(N + 1), s1, amp, s2)
    rx = boxes(C0, C1, [RECT[0], RECT[1]], s1, amp, s2)[:, 0]
    ry = boxes(R0, R1, [RECT[2], RECT[3]], s1, amp, s2)[:, 0]
    fixed = np.outer(ry, rx) - Fy @ np.where(known, kval, 0) @ Fx.T
    # columns: [1, fixed, -module_k ...]; parameters off, gain, gain*b_k  -> nonlinear; instead
    # use gain from a first pass then bounded LS on b
    cols = np.stack([np.outer(Fy[:, i], Fx[:, j]).ravel() for i, j in zip(fi, fj)], 1)
    A = np.hstack([np.ones((obs.size, 1)), fixed.ravel()[:, None], -cols])
    # unconstrained-in-sign gain/off, but b in [0, gain] (gain>0 assumed)
    lb = np.r_[-10, 0.5, np.zeros(len(fi))]
    ub = np.r_[10, 10, np.full(len(fi), 10.0)]
    r = lsq_linear(A, obs.ravel(), bounds=(lb, ub), method='bvls', max_iter=200)
    sol = r.x
    gain = sol[1]
    b = np.clip(sol[2:] / gain, 0, 1)
    rms = np.sqrt(np.mean((A @ sol - obs.ravel()) ** 2))
    if ret:
        return rms, sol, b
    return rms


if __name__ == '__main__':
    if len(sys.argv) > 4:
        p0 = np.array(list(map(float, sys.argv[4:8])) + [0.8, 0.3, 3.0])
    else:
        p0 = np.array([451.48, 184.97, 2.1613, 2.3226, 0.8, 0.3, 3.0])
    print('start rms', solve(p0), flush=True)
    res = minimize(solve, p0, method='Nelder-Mead', options={'xatol': 0.01, 'fatol': 1e-4, 'maxiter': 600})
    print('opt', res.x.round(3), res.fun, flush=True)
    rms, sol, b = solve(res.x, ret=True)
    soft = np.where(known, kval, 0).astype(float)
    soft[fi, fj] = b
    json.dump({'params': res.x.tolist(), 'rms': rms, 'off': sol[0], 'gain': sol[1], 'soft_dark': soft.tolist()}, open(sys.argv[2], 'w'))
    for i in range(N):
        print(''.join(('##' if soft[i, j] > 0.5 else '  ') if not known[i, j] else ('[]' if kval[i, j] else '..') for j in range(N)))
