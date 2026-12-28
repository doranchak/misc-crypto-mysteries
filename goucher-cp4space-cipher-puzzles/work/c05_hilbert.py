"""Cipher 5: 16x16 grid read along a Hilbert curve (Hilbert's 23 problems), then a substitution stage."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
rows = open(B+'/src/ct/05.txt').read().split()
assert len(rows) == 16 and all(len(r) == 16 for r in rows)
def d2xy(n, d):
    x = y = 0; s = 1; t = d
    while s < n:
        rx = 1 & (t//2); ry = 1 & (t ^ rx)
        if ry == 0:
            if rx == 1: x, y = s-1-x, s-1-y
            x, y = y, x
        x += s*rx; y += s*ry; t //= 4; s *= 2
    return x, y
path = [d2xy(16, d) for d in range(256)]
res = []
for flip in range(8):
    def tr(x, y):
        if flip & 1: x = 15-x
        if flip & 2: y = 15-y
        if flip & 4: x, y = y, x
        return x, y
    for rev in (0, 1):
        p = path[::-1] if rev else path
        s = ''.join(rows[tr(x, y)[1]][tr(x, y)[0]] for x, y in p)
        c = clean(s); res.append((ioc(c), flip, rev, s))
res.sort(reverse=True)
for r in res[:4]: print(round(r[0], 3), r[1], r[2], r[3][:80])
best = []
for _, flip, rev, s in res:
    for k in range(26):
        for b in range(26):
            for count_dots in (0, 1):
                out = []; j = 0
                for ch in s:
                    if ch == '.':
                        out.append('.'); j += count_dots; continue
                    out.append(A[(ord(ch)-65 - (k*j + b)) % 26]); j += 1
                o = ''.join(out); best.append((qscore(o), flip, rev, k, b, count_dots, o))
    for r in vig_solve(s, maxp=16): best.append((r[0], flip, rev, r[1], r[2], r[3], r[4]))
best.sort(key=lambda x: -x[0])
for r in best[:5]: print(round(r[0], 3), r[1:6], r[6][:90] if r[0] > -4.8 else '')
# stage 2 found by statistics: Caesar shift depends on (row parity, column parity)
import numpy as np, itertools
eng = np.array([8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,.15,.77,4.0,2.4,6.7,7.5,1.9,.095,6.0,6.3,9.1,2.8,.98,2.4,.15,2.0,.074])/100
sh = {}
for pr in (0, 1):
    for pc in (0, 1):
        v = ''.join(rows[r][c] for r in range(pr, 16, 2) for c in range(pc, 16, 2) if rows[r][c] != '.')
        f = np.bincount(idx(v), minlength=26)
        sh[(pr, pc)] = max(range(26), key=lambda s: (np.roll(f, -s)*np.log(eng)).sum())
print('shifts', sh)
G2 = [''.join('.' if rows[r][c] == '.' else A[(ord(rows[r][c])-65-sh[(r % 2, c % 2)]) % 26] for c in range(16)) for r in range(16)]
print('\n'.join(G2))
cand = []
for flip in range(8):
    def tr(x, y):
        if flip & 1: x = 15-x
        if flip & 2: y = 15-y
        if flip & 4: x, y = y, x
        return x, y
    for rev in (0, 1):
        p = path[::-1] if rev else path
        s = ''.join(G2[tr(x, y)[1]][tr(x, y)[0]] for x, y in p); cand.append((qscore(s), 'hilbert', flip, rev, s))
cand.sort(key=lambda x: -x[0])
for c in cand[:3]: print(round(c[0], 3), c[1:4], c[4] if c[0] > -4.8 else '')
open(B+'/results/05_plain.txt', 'w').write(cand[0][4]+'\n')
