# Brute-force all period-3 Vigenere / Beaufort / variant-Beaufort keys; score tokens (split on space/hyphen)
# by English word log-probability (count_1w top 50k), unknown tokens penalised. Prints top keys + scores only.
import math, re, itertools, sys, os
W = {}
tot = 0
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'count_1w_top50k.txt')):
    w, c = line.split()
    W[w.upper()] = int(c); tot += int(c)
LW = {w: math.log(c/tot) for w, c in W.items()}
import os
CT = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'ciphertext.txt')).read()
L = [ord(c)-65 for c in CT if c.isalpha()]
toks = []  # list of index lists
cur = []; i = 0
for c in CT:
    if c.isalpha():
        cur.append(i); i += 1
    else:
        if cur: toks.append(cur); cur = []
if cur: toks.append(cur)
UNK = -25.0
def score(pt):
    s = 0
    for t in toks:
        w = ''.join(chr(65+pt[j]) for j in t)
        s += LW.get(w, UNK*len(w)/4)
    return s
res = []
for mode in ('vig', 'beau', 'var'):
    for k in itertools.product(range(26), repeat=3):
        if mode == 'vig': pt = [(x-k[j%3]) % 26 for j, x in enumerate(L)]
        elif mode == 'beau': pt = [(k[j%3]-x) % 26 for j, x in enumerate(L)]
        else: pt = [(x+k[j%3]) % 26 for j, x in enumerate(L)]
        res.append((score(pt), mode, ''.join(chr(65+v) for v in k)))
res.sort(reverse=True)
for r in res[:15]: print(round(r[0],1), r[1], r[2])
