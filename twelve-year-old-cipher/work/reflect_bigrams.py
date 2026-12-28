"""Bigram score of reflection pairs (i, S-i) in several reading orders -> detects fold/outside-in placements."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from symmetry_scan import orders
import numpy as np, gzip
base = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/')
B = np.frombuffer(gzip.open(base + '2-grams_english_jarlve_reddit_v1912.gz').read(), dtype=np.uint8).astype(float).reshape(26, 26)
for k, sh in (('1', 9), ('2', 12), ('3', 12)):
    for name, raw in orders(ROWS[k]).items():
        s = caesar(raw, sh); n = len(s); a = np.array([ord(c) - 97 for c in s])
        res = []
        for S in range(40, 2 * n - 40):
            i = np.arange(max(0, S - n + 1), (S + 1) // 2)
            i = i[(S - i) != i]
            if len(i) < 30: continue
            f = B[a[i], a[S - i]].mean(); r = B[a[S - i], a[i]].mean()
            res.append((f, S, 'fwd', len(i))); res.append((r, S, 'rev', len(i)))
        v = np.array([x[0] for x in res]); m, sd = v.mean(), v.std()
        res.sort(reverse=True)
        print('C' + k, name, [(round((x - m) / sd, 1), S, d, L) for x, S, d, L in res[:4]])
