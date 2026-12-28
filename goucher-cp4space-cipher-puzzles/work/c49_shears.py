"""Cipher 49: search products of elementary shears mod 257 (the cat map factors into shears) for the most
isotropic image (structure-tensor eigenvalue ratio), to undo the scrambling."""
import os, itertools, numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
X = np.array(Image.open(B+'/src/cp4space/img/49_feline-cartograph.png').convert('L')).astype(float); N = 257
yy, xx = np.mgrid[0:N, 0:N]
S = {'x+': (1, 1, 0, 1), 'x-': (1, -1, 0, 1), 'y+': (1, 0, 1, 1), 'y-': (1, 0, -1, 1)}
def apply(Y, m):
    a, b, c, d = m; Z = np.empty_like(Y); Z[(a*yy+b*xx) % N, (c*yy+d*xx) % N] = Y; return Z
def aniso(Y):
    gy, gx = np.gradient(Y); J = np.array([[(gx*gx).mean(), (gx*gy).mean()], [(gx*gy).mean(), (gy*gy).mean()]])
    w = np.linalg.eigvalsh(J); return w[0]/w[1]
res = []
seen = set()
for L in range(0, 7):
    for seq in itertools.product(S, repeat=L):
        if any(seq[i][0] == seq[i+1][0] and seq[i][1] != seq[i+1][1] for i in range(L-1)): continue
        M = np.eye(2, dtype=int)
        for s in seq: a, b, c, d = S[s]; M = (np.array([[a, b], [c, d]]) @ M) % N
        key = tuple(M.ravel())
        if key in seen: continue
        seen.add(key)
        Y = apply(X, tuple(M.ravel()))
        res.append((aniso(Y), seq, key))
res.sort(key=lambda r: -r[0])
print([(round(r[0], 3), ''.join(r[1])) for r in res[:6]])
for i, r in enumerate(res[:3]):
    Image.fromarray(apply(X, r[2]).astype(np.uint8)).save(f'/private/tmp/claude-501/s/386591563603/scratchpad/shear_{i}.png')
