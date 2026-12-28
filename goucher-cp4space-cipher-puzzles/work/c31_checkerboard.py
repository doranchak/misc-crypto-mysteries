"""Cipher 31: straddling checkerboard test: for each pair of row-indicator digits, tokenise and
solve the resulting token substitution by hill-climbing (tokens -> letters, several tokens may share a letter)."""
import sys, os, re, random, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
t = open(B+'/src/puzzles/31.txt').read().split('=== COMMENTS')[0]
ds = ''.join(re.findall(r'^\d{40,}$', t, re.M)); open(B+'/src/ct/31.txt', 'w').write(ds+'\n')
print(len(ds))
def tok(ds, rows):
    out = []; i = 0
    while i < len(ds):
        if ds[i] in rows:
            if i+1 >= len(ds): return None
            out.append(ds[i:i+2]); i += 2
        else: out.append(ds[i]); i += 1
    return out
from collections import Counter
res = []
for rows in itertools.combinations('0123456789', 2):
    tk = tok(ds, rows)
    if tk is None: continue
    c = Counter(tk); n = len(tk)
    ic = sum(v*(v-1) for v in c.values())/(n*(n-1))*26
    res.append((ic, rows, len(c), n))
res.sort(reverse=True)
for r in res[:6]: print(r)
from toksolve import solve
for ic, rows, nt, n in res[:4]:
    s, key, txt = solve(tok(ds, rows), restarts=6, iters=15000)
    print(rows, round(s, 3), txt[:100])
