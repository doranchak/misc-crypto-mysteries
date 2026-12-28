"""Score structured permutation families on the Caesar-shifted ciphertexts: rail fence, decimation, Josephus."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from math import gcd
def railfence(n, r, off=0):
    cyc = 2 * (r - 1)
    rails = [[] for _ in range(r)]
    for i in range(n):
        p = (i + off) % cyc
        rails[p if p < r else cyc - p].append(i)
    return [i for rail in rails for i in rail]   # cipher position j holds plaintext index order[j]
def decimation(n, k, start=0): return [(start + j * k) % n for j in range(n)]
def josephus(n, k):
    lst = list(range(n)); out = []; i = 0
    while lst:
        i = (i + k - 1) % len(lst); out.append(lst.pop(i))
    return out
def apply_both(s, order):
    n = len(s)
    a = ''.join(s[order.index(i)] if False else '' for i in [])  # placeholder
    # order[j] = plaintext index at cipher position j  -> plain[order[j]] = s[j]
    p = [''] * n
    for j, i in enumerate(order): p[i] = s[j]
    p1 = ''.join(p)
    # or cipher position order[j] holds plaintext letter j
    p2 = ''.join(s[i] for i in order)
    return p1, p2
for k, sh in (('1', 9), ('2', 12), ('3', 12)):
    s = caesar(CT[k], sh); n = len(s); res = []
    fams = []
    for r in range(2, 80):
        for off in range(0, 2 * (r - 1)):
            fams.append((f'rail r={r} off={off}', railfence(n, r, off)))
    for kk in range(2, n):
        if gcd(kk, n) == 1: fams.append((f'decim k={kk}', decimation(n, kk)))
        fams.append((f'josephus k={kk}', josephus(n, kk)))
    for name, o in fams:
        p1, p2 = apply_both(s, o)
        res.append((score(p1), name + ' A')); res.append((score(p2), name + ' B'))
        res.append((score(p1[::-1]), name + ' A rev')); res.append((score(p2[::-1]), name + ' B rev'))
    res.sort(reverse=True)
    print('Cipher', k, [(round(a, 1), b) for a, b in res[:6]])
