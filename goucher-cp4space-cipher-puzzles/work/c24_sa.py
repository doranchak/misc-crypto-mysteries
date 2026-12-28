"""Cipher 24: hill-climb the columnar transposition (n columns) maximising the pair IoC."""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c24_adfgvx import ct, pair_ioc
import numpy as np
def untrans_perm(ct, perm):  # perm[j] = column read j-th
    n = len(perm); rows = -(-len(ct)//n); full = len(ct) % n or n
    collen = [rows if i < full else rows-1 for i in range(n)]
    cols = [None]*n; p = 0
    for i in perm:
        cols[i] = ct[p:p+collen[i]]; p += collen[i]
    return ''.join(cols[c][r] for r in range(rows) for c in range(n) if r < len(cols[c]))
rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
for n in [int(x) for x in sys.argv[1].split(',')]:
    best = (0, None)
    for rs in range(30):
        perm = list(range(n)); rnd.shuffle(perm); s = pair_ioc(untrans_perm(ct, perm)); stale = 0
        while stale < 400:
            p2 = perm[:]; i, j = rnd.sample(range(n), 2)
            if rnd.random() < 0.5: p2[i], p2[j] = p2[j], p2[i]
            else:
                x = p2.pop(i); p2.insert(j, x)
            s2 = pair_ioc(untrans_perm(ct, p2))
            if s2 > s: perm, s, stale = p2, s2, 0
            else: stale += 1
        if s > best[0]: best = (s, perm)
    print(n, round(best[0], 3), best[1], flush=True)
