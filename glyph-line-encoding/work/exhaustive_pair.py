"""Exhaustive 64x64 search over two consecutive cells of one colour (image-only)."""
import sys, json, itertools
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import abs_reader as A, render as R
from refine_pairs import get, put, local_cost
img, inp, out, col, g = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
A.init(img)
st = json.load(open(inp))['state']
ng = len(st['mid'][0]); c = R.COLS.index(col)
a, b = get(st, c, g), get(st, c, g + 1)
gs = [g - 1, g, g + 1, g + 2]
res = []
for va in itertools.product(range(4), repeat=3):
    for vb in itertools.product(range(4), repeat=3):
        put(st, c, g, va); put(st, c, g + 1, vb)
        res.append((local_cost(st, gs, ng), va, vb))
res.sort()
print('current', a, b)
for r in res[:5]:
    print(r)
put(st, c, g, res[0][1]); put(st, c, g + 1, res[0][2])
json.dump({'state': st}, open(out, 'w'))
t = R.decode(st); open(out.replace('.json', '_text.txt'), 'w').write(t)
print(t[700:800])
