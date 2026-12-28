"""Column-pair / row-pair adjacency scores: detects a keyed columnar (or row) transposition in the printed grid."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np, gzip
base = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/')
B = np.frombuffer(gzip.open(base + '2-grams_english_jarlve_reddit_v1912.gz').read(), dtype=np.uint8).astype(float).reshape(26, 26)
def analyze(G, label):
    R, C = G.shape
    M = np.zeros((C, C))
    for a in range(C):
        for b in range(C):
            if a != b: M[a, b] = B[G[:, a], G[:, b]].mean()
    v = M[~np.eye(C, dtype=bool)]
    z = (M - v.mean()) / v.std()
    np.fill_diagonal(z, -9)
    # best successor for each column
    best = sorted(((z[a, b], a, b) for a in range(C) for b in range(C) if a != b), reverse=True)[:8]
    print(label, 'top pairs (z,a,b):', [(round(x, 1), a, b) for x, a, b in best])
for k, sh in (('1', 9), ('2', 12), ('3', 12)):
    s = caesar(CT[k], sh); W = len(ROWS[k][0]); R = len(s) // W
    G = np.array([ord(c) - 97 for c in s]).reshape(R, W)
    for (r, c) in [(R, W)] + [(d, len(s) // d) for d in range(4, 40) if len(s) % d == 0 and d != R]:
        G = np.array([ord(ch) - 97 for ch in s]).reshape(r, c)
        analyze(G, f'C{k} {r}x{c} cols')
        analyze(G.T, f'C{k} {r}x{c} rows')
