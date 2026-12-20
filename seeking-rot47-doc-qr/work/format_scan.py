# For each of the 32 valid format words, fix the 30 format modules and refit the data modules
# (bounded LS, learned radial kernel from qrfit6) -> residual.  Usage: format_scan.py img qrlib_dir x0 y0 sx sy
import sys, json
sys.path.insert(0, sys.argv[2])
import importlib.util
import numpy as np
argv = sys.argv[:]
sys.argv = ['qrfit6.py', argv[1], '/dev/null', argv[2]] + argv[3:7]
spec = importlib.util.spec_from_file_location('qf6', argv[2] + '/qrfit6.py')
qf6 = importlib.util.module_from_spec(spec); spec.loader.exec_module(qf6)
from qrlib import ALL_FORMATS, decode_format, ECBITS
from scipy.signal import fftconvolve
from scipy.optimize import lsq_linear
d = np.where(qf6.known, qf6.kval, 0.5).astype(float)
for it in range(3):
    K, off = qf6.fit_kernel(d)
    d, rms = qf6.fit_modules(K, off)
print('base rms %.4f' % rms)
f1, f2 = qf6.f1, qf6.f2
fmtpos = f1 + f2
known2 = qf6.known.copy()
for r, c in fmtpos: known2[r, c] = True
fr = np.array([p for p in zip(qf6.fi, qf6.fj) if not known2[p]])
cols = []
for i, j in fr:
    cols.append(-qf6.down(fftconvolve(np.outer(qf6.My[:, i], qf6.Mx[:, j]), K, mode='same')).ravel())
A = np.stack(cols, 1)
res = []
for code, data5 in ALL_FORMATS.items():
    val = np.where(qf6.known, qf6.kval, 0).astype(float)
    bits = [(code >> (14 - k)) & 1 for k in range(15)]
    for k, (r, c) in enumerate(f1): val[r, c] = bits[k]
    for k, (r, c) in enumerate(f2): val[r, c] = bits[k]
    base = qf6.down(fftconvolve(qf6.patch - qf6.My @ val @ qf6.Mx.T, K, mode='same'))
    y = (qf6.obs - off - base).ravel()
    r = lsq_linear(A, y, bounds=(0, 1), method='bvls', max_iter=300)
    rr = np.sqrt(np.mean((A @ r.x - y) ** 2))
    ecl = {v: k for k, v in ECBITS.items()}[data5 >> 3]
    res.append((rr, ecl, data5 & 7, code))
res.sort()
for rr, e, m, code in res[:10]:
    print('rms %.4f  EC %s mask %d  format %s' % (rr, e, m, format(code, '015b')))
print('worst %.4f' % res[-1][0])
# also read soft format bits from the free fit
soft = d
for name, pos in (('copy1', f1), ('copy2', f2)):
    print(name, ''.join('%d' % round(soft[r, c]) for r, c in pos), ' soft', ' '.join('%.2f' % soft[r, c] for r, c in pos))
