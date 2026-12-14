"""Sukhotin's vowel-identification algorithm on the glyph stream (adjacency within lines)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
from collections import defaultdict
L = load()
syms = sorted({g for _, t in L for g in t})
M = defaultdict(int)
for _, t in L:
    for a, b in zip(t, t[1:]):
        if a != b: M[a, b] += 1; M[b, a] += 1
rows = {s: sum(M[s, t] for t in syms) for s in syms}
vow = []
cons = set(syms)
while True:
    s = max(cons, key=lambda s: rows[s])
    if rows[s] <= 0: break
    vow.append((s, rows[s])); cons.discard(s)
    for t in cons: rows[t] -= 2 * M[t, s]
print('vowel-like (order found, residual sum):', vow)
print('consonant-like:', sorted(cons))
