import sys; sys.path.insert(0, 'work')
from k25lib import *
from collections import Counter
def ic(s):
    c = Counter(s); n = len(s)
    return sum(v*(v-1) for v in c.values()) / (n*(n-1)) * 26
def per_ic(s, p):
    cols = [s[i::p] for i in range(p)]
    return sum(ic(c) for c in cols if len(c) > 1) / p
out = []
for name, s in [('K1', K1), ('K2', K2), ('K3', K3), ('K4', K4), ('K4 dark', K4D), ('K4 pale', K4P)]:
    out.append(f'{name:8s} n={len(s)} IC={ic(s):.3f}')
    best = sorted(((per_ic(s, p), p) for p in range(1, 31)), reverse=True)[:6]
    out.append('   top periods: ' + ', '.join(f'{p}:{v:.2f}' for v, p in best))
    c = Counter(s)
    out.append('   freq: ' + ' '.join(f'{k}{c[k]}' for k in AZ))
print('\n'.join(out))
open('results/k4_stats.txt', 'w').write('\n'.join(out) + '\n')
