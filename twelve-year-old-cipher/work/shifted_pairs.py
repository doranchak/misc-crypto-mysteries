"""For every ordered column pair (a,b) and cyclic row offset d, score bigrams (G[r,a], G[r+d,b]).
Detects schemes where columns (or rows) were cyclically rotated by different amounts."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np, gzip
base = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/')
B = np.frombuffer(gzip.open(base + '2-grams_english_jarlve_reddit_v1912.gz').read(), dtype=np.uint8).astype(float).reshape(26, 26)
def run(G, label):
    R, C = G.shape
    S = np.zeros((C, C, R))
    for a in range(C):
        for b in range(C):
            if a == b: continue
            for d in range(R):
                S[a, b, d] = B[G[:, a], np.roll(G[:, b], -d)].mean()
    mask = np.ones_like(S, bool)
    for a in range(C): mask[a, a, :] = False
    v = S[mask]; z = (S - v.mean()) / v.std(); z[~mask] = -9
    flat = np.argsort(z.ravel())[::-1][:8]
    print(label, [(round(z.ravel()[i], 1),) + np.unravel_index(i, z.shape) for i in flat])
    # adjacent columns only
    adj = [(round(z[a, a + 1].max(), 1), int(z[a, a + 1].argmax())) for a in range(C - 1)]
    print('   adjacent a->a+1 best (z, d):', adj)
for k, sh in (('1', 9), ('2', 12), ('3', 12)):
    s = caesar(CT[k], sh); W = len(ROWS[k][0]); R = len(s) // W
    G = np.array([ord(c) - 97 for c in s]).reshape(R, W)
    run(G, f'C{k} cols-rotated')
    run(G.T.copy(), f'C{k} rows-rotated')
