"""Cipher 41: 5x5 tiles, each the same Game of Life oscillator at some phase; phase -> letter (Caesar)."""
import os, sys, numpy as np
from PIL import Image
from scipy.signal import convolve2d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lib import qscore, A
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
g = (np.array(Image.open(B+'/src/cp4space/img/41_cipher41.jpg').convert('L')) < 128).astype(int)
print(g.shape, g.sum())
K = np.ones((3, 3)); K[1, 1] = 0
def step(X):
    n = convolve2d(X, K, mode='same'); return ((n == 3) | ((X == 1) & (n == 2))).astype(int)
T = g.shape[0]//5
tiles = [np.pad(g[r*T:(r+1)*T, c*T:(c+1)*T], 10) for r in range(5) for c in range(5)]
# period of tile 0
X = tiles[0].copy(); seq = [X]
for i in range(1, 400):
    X = step(X); seq.append(X)
    if np.array_equal(X, tiles[0]): print('period', i); break
P = len(seq)-1
phases = []
for t in tiles:
    m = [i for i in range(P) if np.array_equal(seq[i], t)]
    phases.append(m[0] if m else None)
print(phases)
if None not in phases:
    for sh in range(26):
        s = ''.join(A[(p+sh) % 26] for p in phases)
        print(sh, s, round(qscore(s), 2))
