import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from pivots import find_pivots
lp = find_pivots(z.P)
print('letter-level pivots in transposed plaintext grid:', len(lp))
from collections import Counter
print(Counter((p['a'], p['b']) for p in lp))
import math
tot = 0
cnt = {l: Counter(s for s, ll in zip(z.C, z.P) if ll == l) for l in z.HOMS}
def pmatch(l, mode):
    n = len(z.HOMS[l])
    if mode == 'uniform': return 1 / n
    c = cnt[l]; N = sum(c.values())
    return sum((v / N) ** 2 for v in c.values())
for mode in ('uniform', 'freq'):
    e = 0
    for p in lp:
        pr = 1
        for (x, y), (u, v) in zip(p['arm1'], p['arm2']):
            pr *= pmatch(z.P[x * 17 + y], mode)
        e += pr
    print(mode, 'expected # symbol pivots (approx, independent)', round(e, 3))
for p in lp[:0]: pass
print(' '.join(p['tri'] for p in lp))
