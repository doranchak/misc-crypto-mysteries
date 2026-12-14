"""Non-injective (homophonic-allowed) CSP: numbers -> letters, same number = same letter."""
import sys, math, collections
sys.path.insert(0, '.')
from patmatch import lex
A = [7,15,7]; C = [2,1,8,2,17,10,9,4]; G = [17,10,4,13,17,9]; D = [9,13,17]; E = [8,6]
F = [4,5,5,9,2,13,7,5,9,2,17,9]
def ok(seq, w):
    m = {}
    for x, ch in zip(seq, w):
        if m.setdefault(x, ch) != ch: return False
    return True
bylen = collections.defaultdict(list)
for w, v in lex.items():
    s = sum(v)
    if s >= 3: bylen[len(w)].append((w, math.log(1+s)))
def cands(seq): return [(w, s) for w, s in bylen[len(seq)] if ok(seq, w)]
def merge(m, seq, w):
    m = dict(m)
    for x, ch in zip(seq, w):
        if m.setdefault(x, ch) != ch: return None
    return m
cA, cC, cG = cands(A), cands(C), cands(G)
print(len(cA), len(cC), len(cG))
prefixes = collections.Counter()
for w, v in lex.items():
    if sum(v) >= 3:
        for k in range(1, len(w)+1): prefixes[w[:k]] += sum(v)
res = []
for wc, sc in cC:
    m1 = merge({}, C, wc)
    for wg, sg in cG:
        m2 = merge(m1, G, wg)
        if m2 is None: continue
        d = ''.join(m2[x] for x in D)
        if d not in prefixes: continue
        for wa, sa in cA:
            m3 = merge(m2, A, wa)
            if m3 is None: continue
            nd = len(set(m3.values()))
            res.append((sc+sg+sa+math.log(1+prefixes[d]), wa, wc, wg, d, ''.join(m3.get(x, '.') for x in E), ''.join(m3.get(x, '.') for x in F), nd, len(m3)))
res.sort(reverse=True)
print(len(res))
with open('../results/csp2_all.tsv', 'w') as fo:
    for r in res: fo.write('\t'.join(map(str, r)) + '\n')
for r in res[:30]: print(round(r[0],1), *r[1:])
