"""Cipher 24: 828 = 36 x 23. Treat ct as 36 columns of 23; find the ordered pairing of columns
(first/second ADFGVX coordinate) that maximises the IoC of the 414 resulting pairs."""
import sys, os, random, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c24_adfgvx import ct
m = {c: i for i, c in enumerate('ADFGVX')}
a = np.array([m[c] for c in ct])
R = 23; N = 36
cols = a.reshape(N, R)  # column k = ct[23k:23k+23] (columns read off in key order)
def score(pairs):
    f = np.zeros(36)
    for i, j in pairs:
        f += np.bincount(cols[i]*6 + cols[j], minlength=36)
    n = f.sum(); return (f*(f-1)).sum()/(n*(n-1))*36
rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
best = (0, None)
for rs in range(40):
    p = list(range(N)); rnd.shuffle(p)
    pairs = [(p[2*k], p[2*k+1]) for k in range(18)]; s = score(pairs); stale = 0
    while stale < 3000:
        q = [list(x) for x in pairs]
        r = rnd.random()
        k, l = rnd.sample(range(18), 2)
        if r < 0.3: q[k].reverse()
        else:
            x, y = rnd.randrange(2), rnd.randrange(2); q[k][x], q[l][y] = q[l][y], q[k][x]
        q = [tuple(x) for x in q]; s2 = score(q)
        if s2 > s: pairs, s, stale = q, s2, 0
        else: stale += 1
    if s > best[0]: best = (s, sorted(pairs)); print(round(s, 3), best[1], flush=True)
