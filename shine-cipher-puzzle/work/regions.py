# Union triangles across soft edges; decide plate/background from the brightness step across sharp edges.
import sys, json
import numpy as np
E = json.load(open(sys.argv[1]))
tris = [tuple(t) for t in E['tris']]
idx = {t: i for i, t in enumerate(tris)}
par = list(range(len(tris)))
def f(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
sharpE = []
for e in E['edges']:
    sh = abs(e['step']) - 2 * e['soft']
    i, j = idx[tuple(e['t1'])], idx[tuple(e['t2'])]
    if sh < 8:
        par[f(i)] = f(j)
    else:
        sharpE.append((i, j, e['step']))
roots = {}
for i in range(len(tris)): roots.setdefault(f(i), []).append(i)
print('regions', len(roots), 'sizes', sorted((len(v) for v in roots.values()), reverse=True)[:20])
# region adjacency votes
from collections import defaultdict
vote = defaultdict(lambda: [0, 0])  # region -> [brighter count, darker count]
pairs = defaultdict(list)
for i, j, st in sharpE:
    ri, rj = f(i), f(j)
    if ri == rj:
        print('sharp edge inside region!', tris[i], tris[j]); continue
    if st > 0: vote[ri][0] += 1; vote[rj][1] += 1
    else: vote[ri][1] += 1; vote[rj][0] += 1
    pairs[(min(ri, rj), max(ri, rj))].append(st if ri < rj else -st)
mixed = [(r, v, len(roots[r])) for r, v in vote.items() if v[0] and v[1]]
print('regions with mixed votes', len(mixed))
for m in mixed[:30]: print(m, [tris[k] for k in roots[m[0]][:3]])
bg = max(roots, key=lambda r: len(roots[r]))
print('largest region', len(roots[bg]), vote[bg])

# classification
cls = {}
for r, members in roots.items():
    v = vote.get(r, [0, 0])
    c = 1 if v[0] > 0 else (0 if v[1] > 0 else -1)
    for k in members: cls[tris[k]] = c
print('plates', sum(1 for c in cls.values() if c == 1), 'bg', sum(1 for c in cls.values() if c == 0), 'unknown', sum(1 for c in cls.values() if c == -1))
print('unknown tris', [t for t, c in cls.items() if c == -1])
json.dump([[a, b, up, c] for (a, b, up), c in cls.items()], open(sys.argv[2], 'w'))
