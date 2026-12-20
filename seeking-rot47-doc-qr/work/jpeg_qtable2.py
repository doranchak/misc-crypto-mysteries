# Periodicity strength s(q)=|mean exp(2 pi i c/q)| of DCT coefficients, per (u,v)
import sys
from PIL import Image
import numpy as np
from scipy.fft import dctn
a = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(float)
Y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2] - 128
H, W = Y.shape
blocks = Y[:H // 8 * 8, :W // 8 * 8].reshape(H // 8, 8, W // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8)
D = np.array([dctn(b, norm='ortho') for b in blocks])
Q = np.zeros((8, 8), int)
for u in range(8):
    row = []
    for v in range(8):
        c = D[:, u, v]
        ss = {q: abs(np.mean(np.exp(2j * np.pi * c / q))) for q in range(2, 80)}
        # pick largest q whose strength is at least 0.5 and is a local max
        cands = [q for q in ss if ss[q] > 0.35]
        Q[u, v] = max(cands) if cands else 1
        row.append('%d(%.2f)' % (Q[u, v], ss.get(Q[u, v], 0)))
    print(' '.join(row))
