import sys, math, itertools
sys.path.insert(0, '.')
from patmatch import matches, lex
A = [7,15,7]; C = [2,1,8,2,17,10,9,4]; G = [17,10,4,13,17,9]; D = [9,13,17]; E = [8,6]
F = [4,5,5,9,2,13,7,5,9,2,17,9]
def cands(s): return [(w, math.log(1+sum(lex[w]))) for c, w in matches(s, 1)]
cA, cC, cG = cands(A), cands(C), cands(G)
def merge(m, seq, w):
    m = dict(m)
    for x, ch in zip(seq, w):
        if x in m and m[x] != ch: return None
        m[x] = ch
    if len(set(m.values())) != len(m): return None
    return m
res = []
for (wc, sc) in cC:
    m1 = merge({}, C, wc)
    for (wg, sg) in cG:
        m2 = merge(m1, G, wg)
        if m2 is None: continue
        for (wa, sa) in cA:
            m3 = merge(m2, A, wa)
            if m3 is None: continue
            res.append((sc+sg+sa, wa, wc, wg, ''.join(m3.get(x, '.') for x in D), ''.join(m3.get(x, '.') for x in E), ''.join(m3.get(x, '.') for x in F)))
res.sort(reverse=True)
print(len(res))
for r in res[:40]: print(round(r[0],1), *r[1:])
