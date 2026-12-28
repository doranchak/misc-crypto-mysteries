"""Cipher 49: iterate Arnold's cat map on the 257x257 image until a picture appears (neighbour correlation peak)."""
import os, numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
X = np.array(Image.open(B+'/src/cp4space/img/49_feline-cartograph.png').convert('L')).astype(float)
N = X.shape[0]; assert X.shape == (N, N)
yy, xx = np.mgrid[0:N, 0:N]
best = []
for variant, (a, b, c, d) in {'2111': (2, 1, 1, 1), '1112': (1, 1, 1, 2), '1101': (1, 1, 0, 1)}.items():
    Y = X.copy()
    for it in range(1, 400):
        Z = np.empty_like(Y); Z[(a*yy+b*xx) % N, (c*yy+d*xx) % N] = Y; Y = Z
        corr = min(np.corrcoef(Y[:, :-1].ravel(), Y[:, 1:].ravel())[0, 1], np.corrcoef(Y[:-1, :].ravel(), Y[1:, :].ravel())[0, 1])
        best.append((corr, variant, it))
        if np.array_equal(Y, X): print(variant, 'period', it); break
best.sort(reverse=True); print(best[:5])
corr, variant, it = best[0]
a, b, c, d = {'2111': (2, 1, 1, 1), '1112': (1, 1, 1, 2), '1101': (1, 1, 0, 1)}[variant]
Y = X.copy()
for _ in range(it):
    Z = np.empty_like(Y); Z[(a*yy+b*xx) % N, (c*yy+d*xx) % N] = Y; Y = Z
Image.fromarray(Y.astype(np.uint8)).save(B+'/img/49_unscrambled.png')
