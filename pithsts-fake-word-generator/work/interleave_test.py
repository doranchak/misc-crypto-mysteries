"""Test whether each token is an order-preserving interleaving (merge) of two
common English words, or a concatenation / insertion of words.
Usage: python3 -I interleave_test.py [data/count_1w_top50k.txt]"""
import sys
from functools import lru_cache
import os
wl = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'count_1w_top50k.txt')
W = {}
for i, l in enumerate(open(wl)):
    w, c = l.split()
    if w.isalpha() and len(w) >= 2:
        W[w.upper()] = i
    if i > 40000:
        break
toks = 'PITHSTS ADLIARVERTIANG BOXTONY PATROTTENONDAL DIFFETRUCTION MOHANNELES ECH NESSESSEKIRUBAHEJELINK'.split()

def is_subseq(w, t):
    it = iter(t)
    return all(ch in it for ch in w)

def complement_candidates(t, w):
    # all ways to remove subsequence w from t; return set of remainders
    res = set()
    def rec(i, j, rem):
        if j == len(w):
            res.add(rem + t[i:]); return
        if i == len(t): return
        if len(res) > 2000: return
        if t[i] == w[j]:
            rec(i+1, j+1, rem)
        rec(i+1, j, rem + t[i])
    rec(0, 0, '')
    return res

for t in toks:
    found = []
    cands = [w for w in W if 3 <= len(w) <= len(t)-2 and is_subseq(w, t)]
    for w in cands:
        for r in complement_candidates(t, w):
            if r in W and len(r) >= 3:
                found.append((W[w] + W[r], w, r))
    found.sort()
    print(t, len(found), [(a, b) for _, a, b in found[:12]])
