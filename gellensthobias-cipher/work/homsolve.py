"""Homophonic (many-to-one) n-gram solver with pins; letter-frequency prior to stop collapse onto 'e'.
usage: homsolve.py corpus tx pins [R] [I]"""
import sys, math, random, collections, re
import numpy as np
from lmsolve import load_corpus, LM, parse
corpus, tx = sys.argv[1], sys.argv[2]
pins = dict(p.split('=') for p in sys.argv[3].split(',')) if sys.argv[3] else {}
R = int(sys.argv[4]) if len(sys.argv) > 4 else 6
I = int(sys.argv[5]) if len(sys.argv) > 5 else 40000
text, alpha = load_corpus(corpus); lm = LM(text[:3_000_000], alpha)
cf = collections.Counter(c for c in text if c != ' '); tot = sum(cf.values())
pf = {c: cf[c] / tot for c in alpha}
words = [[g[0] for g in w] for w in parse(tx)]
flat = [g for w in words for g in w]; N = len(flat)
gc = collections.Counter(flat)
classes = sorted(gc); free = [c for c in classes if c not in pins]
L = len(alpha)
def score(key):
    ids = []
    for w in words: ids += [key[g] for g in w] + [0]
    s = lm.score_ids(ids[:-1])
    # multinomial letter-frequency penalty (KL-ish) to discourage collapse
    lc = collections.Counter()
    for g, c in gc.items(): lc[key[g]] += c
    pen = sum(c * math.log(max(1e-4, pf[alpha[l - 1]]) ) - c * math.log(c / N) for l, c in lc.items())
    return s + 0.5 * pen
for r in range(R):
    rnd = random.Random(r)
    key = {c: rnd.randrange(L) + 1 for c in classes}
    for c, v in pins.items(): key[c] = alpha.index(v) + 1
    cur = score(key); best = cur; bk = dict(key)
    for it in range(I):
        T = 3.0 * (0.03 / 3.0) ** (it / I)
        c = rnd.choice(free); old = key[c]; key[c] = rnd.randrange(L) + 1
        new = score(key)
        if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
        else: key[c] = old
        if cur > best: best = cur; bk = dict(key)
    pt = ' '.join(''.join(alpha[bk[g] - 1] for g in w) for w in words)
    print(f'[{r}] {best:.1f}', pt, flush=True)
    print('    ', {c: alpha[bk[c]-1] for c in classes}, flush=True)
