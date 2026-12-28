"""Per-letter self-similarity scan (translation & reflection) in several reading orders of the printed grid."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import Counter
import numpy as np
def orders(G):
    R, C = len(G), len(G[0])
    return {'rows': ''.join(G), 'snake': ''.join(G[r] if r % 2 == 0 else G[r][::-1] for r in range(R)),
            'cols': ''.join(G[r][c] for c in range(C) for r in range(R)),
            'snakecols': ''.join(G[r if c % 2 == 0 else R - 1 - r][c] for c in range(C) for r in range(R))}
def scan(s, top=4):
    n = len(s); out = []
    for L in sorted(set(s)):
        pos = np.array([i for i, ch in enumerate(s) if ch == L])
        if len(pos) < 5: continue
        p = len(pos) / n
        dif = Counter((b - a) for ai, a in enumerate(pos) for b in pos[ai + 1:])
        sm = Counter((a + b) for ai, a in enumerate(pos) for b in pos[ai + 1:])
        for d, m in dif.items():
            e = (n - d) * p * p
            if m >= 6: out.append(((m - e) / np.sqrt(e), L, 'T', d, m))
        for S, m in sm.items():
            npairs = min(S, 2 * n - 2 - S) // 2 + 1
            e = npairs * p * p
            if m >= 6: out.append(((m - e) / np.sqrt(e), L, 'R', S, m))
    out.sort(reverse=True)
    return out[:top]
for k in '123':
    for name, s in orders(ROWS[k]).items():
        print('C' + k, name, [(round(z, 1), L, t, d, m) for z, L, t, d, m in scan(s)])
