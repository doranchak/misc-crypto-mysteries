"""Crib-drag a probable word under Beaufort (K = C + P) and rank offsets by how German the implied key fragment reads.
   usage: python -I crib_drag.py WORD [WORD ...]"""
import os, sys, numpy as np, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cipher import CT, A
Q = np.fromfile(os.path.join(HERE, '..', 'results', 'de_quad.bin'), dtype=np.float32)
def qs(s):
    v = [A.index(c) for c in s]
    return sum(Q[((v[i]*26 + v[i+1])*26 + v[i+2])*26 + v[i+3]] for i in range(len(v) - 3)) / max(1, len(v) - 3)
res = {}
for w in sys.argv[1:]:
    rows = []
    for off in range(len(CT) - len(w) + 1):
        frag = ''.join(A[(A.index(c) + A.index(p)) % 26] for c, p in zip(CT[off:off + len(w)], w))
        rows.append((qs(frag), off, frag))
    rows.sort(reverse=True)
    sc = [r[0] for r in rows]; m = sum(sc) / len(sc); sd = (sum((x - m) ** 2 for x in sc) / len(sc)) ** .5
    print(w, 'top offsets (mean quadgram logp of key fragment, z):')
    for s, off, frag in rows[:5]: print(f'   off={off:2d} key-fragment={frag}  {s:.2f}  z={(s-m)/sd:+.1f}')
    res[w] = [{'offset': o, 'fragment': f, 'score': float(s), 'z': float((s - m) / sd)} for s, o, f in rows]
json.dump(res, open(os.path.join(HERE, '..', 'results', 'crib_drag.json'), 'w'), indent=1)
