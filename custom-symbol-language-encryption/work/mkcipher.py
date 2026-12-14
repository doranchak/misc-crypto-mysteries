"""Write numeric cipher files for azsolve: one glyph id -> integer.
variants: nospace (all glyphs), lines (line breaks as symbol 99 to be fixed as space)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
L = load()
ids = []
for _, t in L:
    for g in t:
        if g not in ids: ids.append(g)
num = {g: i + 1 for i, g in enumerate(ids)}
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
json.dump(num, open(os.path.join(out, 'symnum.json'), 'w'))
open(os.path.join(out, 'nospace.txt'), 'w').write(' '.join(str(num[g]) for _, t in L for g in t) + '\n')
seq = []
for _, t in L:
    seq += [num[g] for g in t] + [99]
open(os.path.join(out, 'lines.txt'), 'w').write(' '.join(map(str, seq[:-1])) + '\n')
print(num)
