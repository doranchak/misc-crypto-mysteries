"""Search pale-letter relations with mixed numberings (std / UNMASKED / KRYPTOS) against neighbours and the dark-derived letters."""
import sys, itertools; sys.path.insert(0, 'work')
from k25lib import *
import numpy as np
U = keyed('UNMASKED')
NUM = {'std': AZ, 'UNM': U}
def ic(a):
    c = np.bincount(np.asarray(a) % 26, minlength=26); n = len(a); return (c*(c-1)).sum()/(n*(n-1))*26
D = K4D; P = K4P
xD = [AZ.index(c) for c in D]
S = [None] + [U[(xD[i] + xD[i-1]) % 26] for i in range(1, 162)]   # S[i] from D[i-1], D[i]
# candidate "other" sequences aligned to pale index k
others = {}
for off in range(-2, 3):
    others[f'D[k{off:+d}]'] = [D[k+off] if 0 <= k+off < 162 else None for k in range(162)]
    others[f'P[k{off:+d}]'] = [P[k+off] if 0 <= k+off < 162 and off != 0 else None for k in range(162)]
    others[f'S[k{off:+d}]'] = [S[k+off] if 0 <= k+off < 162 else None for k in range(162)]
res = []
for oname, O in others.items():
    if all(o is None for o in O): continue
    for n1, n2 in itertools.product(NUM, NUM):
        for sgn in (1, -1):
            v = [(NUM[n1].index(P[k]) + sgn * NUM[n2].index(O[k])) % 26 for k in range(162) if O[k] is not None]
            if len(v) > 100: res.append((ic(v), oname, n1, n2, sgn))
    # three-term: P[k] with two others
for (o1, O1), (o2, O2) in itertools.combinations(others.items(), 2):
    for n in NUM:
        for s1, s2 in itertools.product((1, -1), repeat=2):
            v = [(NUM[n].index(P[k]) + s1*NUM[n].index(O1[k]) + s2*NUM[n].index(O2[k])) % 26 for k in range(162) if O1[k] and O2[k]]
            if len(v) > 100: res.append((ic(v), o1 + '&' + o2, n, n, (s1, s2)))
res.sort(key=lambda r: -r[0])
with open('results/pale_search.txt', 'w') as f:
    for r in res: f.write('%.3f %s %s %s %s\n' % r)
for r in res[:15]: print('%.3f %s %s %s %s' % r)
print(len(res))
