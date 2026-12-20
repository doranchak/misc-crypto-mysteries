# Fix format (EC L, mask 7), refit data modules softly, read codewords and compare to pad bytes
import sys, json
sys.path.insert(0, sys.argv[2])
import importlib.util
import numpy as np
argv = sys.argv[:]
sys.argv = ['qrfit6.py', argv[1], '/dev/null', argv[2]] + argv[3:7]
spec = importlib.util.spec_from_file_location('qf6', argv[2] + '/qrfit6.py')
qf6 = importlib.util.module_from_spec(spec); spec.loader.exec_module(qf6)
from qrlib import data_positions, MASKS, bch_format
from scipy.signal import fftconvolve
from scipy.optimize import lsq_linear
FMT = int(argv[7], 2) if len(argv) > 7 else 0b110100101110110
MASK = int(argv[8]) if len(argv) > 8 else 7
d = np.where(qf6.known, qf6.kval, 0.5).astype(float)
bits = [(FMT >> (14 - k)) & 1 for k in range(15)]
fixed = qf6.known.copy()
val = np.where(qf6.known, qf6.kval, 0).astype(float)
for k, (r, c) in enumerate(qf6.f1): val[r, c] = bits[k]; fixed[r, c] = True
for k, (r, c) in enumerate(qf6.f2): val[r, c] = bits[k]; fixed[r, c] = True
d = np.where(fixed, val, 0.5)
pos = data_positions(2)
for it in range(4):
    K, off = qf6.fit_kernel(d)
    base = qf6.down(fftconvolve(qf6.patch - qf6.My @ np.where(fixed, val, 0) @ qf6.Mx.T, K, mode='same'))
    A = np.stack([-qf6.down(fftconvolve(np.outer(qf6.My[:, i], qf6.Mx[:, j]), K, mode='same')).ravel() for i, j in pos], 1)
    y = (qf6.obs - off - base).ravel()
    r = lsq_linear(A, y, bounds=(0, 1), method='bvls', max_iter=300)
    for (i, j), v in zip(pos, r.x): d[i, j] = v
    print('iter', it, 'rms %.4f' % np.sqrt(np.mean((A @ r.x - y) ** 2)), flush=True)
soft = np.array([d[i, j] for i, j in pos])
maskbits = np.array([int(MASKS[MASK](i, j)) for i, j in pos])
# unmasked soft value: probability-ish of bit=1
um = np.where(maskbits == 1, 1 - soft, soft)
hard = (um > 0.5).astype(int)
cws = [int(''.join(map(str, hard[8 * k:8 * k + 8])), 2) for k in range(44)]
conf = [np.min(np.abs(um[8 * k:8 * k + 8] - 0.5)) for k in range(44)]
print('codewords:', ' '.join('%02X' % c for c in cws))
print('min conf :', ' '.join('%02d' % int(c * 100) for c in conf))
for k in range(34):
    pad = 0xEC if (k % 2 == 0) else 0x11
    print(k, '%02X' % cws[k], format(cws[k], '08b'), ''.join('%d' % int(round(v * 9)) for v in um[8 * k:8 * k + 8]))
json.dump({'pos': pos, 'soft_dark_module': soft.tolist(), 'unmasked_soft': um.tolist(), 'K': K.tolist(), 'off': off}, open('results/soft_L7.json', 'w'))
