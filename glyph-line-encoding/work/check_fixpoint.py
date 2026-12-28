"""Confirm the final reading is a fixpoint: no single cell can be changed to fit the image better.
Also report per-cell margins (cost of the 2nd-best value minus best) and compare text with the candidate."""
import sys, json, itertools
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import abs_reader as A, render as R
from refine_pairs import get, put
img, inp, cand, out = sys.argv[1:5]
A.init(img)
st = json.load(open(inp))['state']
ng = len(st['mid'][0])
changed, margins = 0, {}
for c in range(4):
    for g in range(ng):
        cur = get(st, c, g)
        sc = []
        for v in itertools.product(range(4), repeat=3):
            put(st, c, g, v); sc.append((A.cost(st, g, ng), v))
        put(st, c, g, cur)
        sc.sort()
        if sc[0][1] != cur:
            changed += 1
            print('would change', R.COLS[c], g, cur, '->', sc[0][1])
        curcost = [s for s, v in sc if v == cur][0]
        other = min(s for s, v in sc if v != cur)
        margins[f'{R.COLS[c]},{g}'] = other - curcost
t = R.decode(st)
C = open(cand).read().strip().upper()
print('cells that would change:', changed)
print('text == candidate (+3 pad spaces):', t == C + ' ' * (len(t) - len(C)), len(C), len(t))
m = sorted(margins.values())
print('smallest margins', [round(x) for x in m[:8]], 'median', round(m[len(m)//2]))
json.dump(margins, open(out, 'w'))
