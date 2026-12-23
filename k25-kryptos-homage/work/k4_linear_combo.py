"""Search small linear combinations of nearby K4 letters (standard A=0) for language-like IC."""
import sys, itertools; sys.path.insert(0, 'work')
from k25lib import *
from collections import Counter
import numpy as np
def ic(a):
    c = np.bincount(a, minlength=26); n = len(a); return (c*(c-1)).sum()/(n*(n-1))*26
x = np.array([AZ.index(c) for c in K4])
N = len(x)
# terms relative to a position j in the full 324 stream: offsets -4..+4
res = []
offs = list(range(-4, 5))
for parity in (0, 1):  # j even = dark, odd = pale
    js = np.arange(4 + parity, N - 4, 2)
    for k in (2, 3):
        for terms in itertools.combinations(offs, k):
            if 0 not in terms: continue
            for coefs in itertools.product((1, -1), repeat=k):
                if coefs[terms.index(0)] != 1: continue
                v = sum(c * x[js + t] for c, t in zip(coefs, terms)) % 26
                res.append((ic(v), 'dark' if parity == 0 else 'pale', terms, coefs))
res.sort(key=lambda r: -r[0])
with open('results/k4_linear_combo.txt', 'w') as f:
    for r in res: f.write('%.3f %s %s %s\n' % r)
for r in res[:20]: print('%.3f %s %s %s' % r)
print(len(res), 'combos')
