"""Exact anagrams of the 10 cipher letters ACEIMPRSTY as 1-3 English words
(top-30k words of Norvig's count_1w list). Prints the best-ranked phrases only."""
import sys, collections, itertools
WL = sys.argv[1]
target = collections.Counter('ACEIMPRSTY'.lower())
words = []
for i, line in enumerate(open(WL)):
    w, c = line.split()[:2]
    if i >= 30000: break
    if len(w) < 2 and w not in ('a', 'i'): continue
    cw = collections.Counter(w)
    if all(cw[k] <= target[k] for k in cw):
        words.append((w, i))
print('candidate words:', len(words))
rank = dict(words)
bylen = collections.defaultdict(list)
for w, r in words: bylen[len(w)].append(w)
res = set()
wl = [w for w, _ in words]
def sub(c, w):
    c = c.copy(); c.subtract(Counter(w)); return c
from collections import Counter
for w1 in wl:
    c1 = target - Counter(w1)
    if sum(c1.values()) == 0:
        res.add((w1,)); continue
    for w2 in wl:
        if w2 < w1: continue
        cw2 = Counter(w2)
        if any(cw2[k] > c1[k] for k in cw2): continue
        c2 = c1 - cw2
        n = sum(c2.values())
        if n == 0: res.add((w1, w2)); continue
        for w3 in bylen[n]:
            if w3 < w2: continue
            if Counter(w3) == c2: res.add((w1, w2, w3))
scored = sorted(res, key=lambda t: max(rank[w] for w in t))
print('phrases:', len(scored))
for t in scored[:60]:
    print(' '.join(t).upper(), max(rank[w] for w in t))
