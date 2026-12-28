import sys, collections
sys.path.insert(0, 'work')
from transcript import TOKENS, PUNCT
seq = [t for l in TOKENS for t in l]
phr = []; cur = []
for t in seq:
    if t in PUNCT:
        if cur: phr.append(cur); cur = []
    else: cur.append(t)
if cur: phr.append(cur)
syms = [t for t in seq if t not in PUNCT]
c = collections.Counter(syms)
print('N', len(syms), 'types', len(c))
# bigrams within phrases
bg = collections.Counter()
for p in phr:
    for a, b in zip(p, p[1:]): bg[(a, b)] += 1
print('top bigrams', [(a+b, n) for (a, b), n in bg.most_common(30)])
# Sukhotin
S = sorted(c)
M = {a: {b: 0 for b in S} for a in S}
for (a, b), n in bg.items():
    if a != b: M[a][b] += n; M[b][a] += n
rs = {a: sum(M[a].values()) for a in S}
vow = []
while True:
    a = max((x for x in S if x not in vow), key=lambda x: rs[x])
    if rs[a] <= 0: break
    vow.append(a)
    for b in S:
        if b not in vow: rs[b] -= 2 * M[b][a]
print('Sukhotin vowels', vow)
# left/right neighbour sets
for a in sorted(c, key=lambda x: -c[x]):
    L = collections.Counter(); R = collections.Counter()
    for p in phr:
        for i, t in enumerate(p):
            if t == a:
                L[p[i-1] if i else '^'] += 1; R[p[i+1] if i+1 < len(p) else '$'] += 1
    print(a, c[a], 'L:', ''.join(k*v for k, v in L.most_common()), ' R:', ''.join(k*v for k, v in R.most_common()))
