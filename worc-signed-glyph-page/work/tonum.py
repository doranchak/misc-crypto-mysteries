"""Convert the glyph-code transcription into a numeric cipher file for azsolve (one integer per glyph)."""
import sys
sys.path.insert(0, 'work')
from stats import load
src, out = sys.argv[1], sys.argv[2]
merge = dict(a.split('=') for a in sys.argv[3:])  # optional merges CODE=CODE2
L = load(src)
seq = [merge.get(t, t) for l in L for t in l]
codes = sorted(set(seq)); idx = {c: i + 1 for i, c in enumerate(codes)}
open(out, 'w').write(' '.join(str(idx[t]) for t in seq) + '\n')
open(out + '.codes', 'w').write('\n'.join(f'{idx[c]} {c}' for c in codes) + '\n')
print(len(seq), len(codes))
