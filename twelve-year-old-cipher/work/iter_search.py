"""Iterated simple transpositions: repeated odd/even splits, rail fences composed, decimation mod n±1."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from perm_search import railfence  # noqa
def compose(a, b):  # apply a then b : cipher = b(a(plain))
    return [a[i] for i in b]
def ident(n): return list(range(n))
def apply(s, order): return ''.join(s[i] for i in order)
def invert(order):
    inv = [0] * len(order)
    for j, i in enumerate(order): inv[i] = j
    return inv
for k, sh in (('1', 9), ('2', 12), ('3', 12)):
    s = caesar(CT[k], sh); n = len(s); res = []
    rails = {r: railfence(n, r) for r in range(2, 16)}
    for r1 in range(2, 16):
        for r2 in range(2, 16):
            o = compose(rails[r1], rails[r2])
            for nm, oo in (('fwd', o), ('inv', invert(o))):
                p = apply(s, oo); res.append((score(p), f'rail {r1}+{r2} {nm}')); res.append((score(p[::-1]), f'rail {r1}+{r2} {nm} rev'))
    # repeated rail r applied t times
    for r in range(2, 16):
        o = ident(n)
        for t in range(1, 40):
            o = compose(o, rails[r])
            for nm, oo in (('fwd', o), ('inv', invert(o))):
                p = apply(s, oo); res.append((score(p), f'rail {r} x{t} {nm}'))
    # decimation with modulus m in {n-1, n+1} handling: positions 0..n-1, multiply mod m, skip out of range
    for m in (n - 1, n + 1, n + 2):
        for kk in range(2, m):
            seq = [(j * kk) % m for j in range(m)]
            seq = [x for x in seq if x < n]
            if len(set(seq)) != n: continue
            for nm, oo in (('fwd', seq), ('inv', invert(seq))):
                p = apply(s, oo); res.append((score(p), f'decim mod {m} k={kk} {nm}'))
    res.sort(reverse=True)
    print('Cipher', k, [(round(a, 1), b) for a, b in res[:5]], flush=True)
