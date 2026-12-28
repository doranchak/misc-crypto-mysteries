"""Challenge 12: composition search. Text -> (up to 2 simple maps) -> Vigenere/variant/Beaufort with a
candidate key -> (up to 2 simple maps); scored by dictionary word cover. Usage: ch12_compose.py KEY..."""
import sys, itertools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ch12_lib import A, QW, atbash, qwerty_dec, seg_score
qe = lambda t: ''.join(QW[A.index(c)] for c in t)
cs = lambda k: (lambda t: ''.join(A[(A.index(c) + k) % 26] for c in t))
prims = {'qd': qwerty_dec, 'qe': qe, 'ab': atbash, 'rev': lambda t: t[::-1], 'c+1': cs(1), 'c-1': cs(-1),
         'c+3': cs(3), 'c-3': cs(-3), 'r13': cs(13)}
comps = [('', lambda t: t)]
for n in (1, 2):
    for combo in itertools.product(prims.items(), repeat=n):
        fs = [c[1] for c in combo]
        def f(t, fs=fs):
            for g in fs: t = g(t)
            return t
        comps.append(('+'.join(c[0] for c in combo), f))
def vig(t, k, op):
    return ''.join(A[{'dec': A.index(c) - A.index(k[i % len(k)]), 'enc': A.index(c) + A.index(k[i % len(k)]),
                      'beau': A.index(k[i % len(k)]) - A.index(c)}[op] % 26] for i, c in enumerate(t))
res = []
for base in ['GYKWFOFERYWK', 'VCWVXBYNZM']:
    for pn, pre in comps:
        t = pre(base)
        for k in sys.argv[1:]:
            for op in ('dec', 'enc', 'beau'):
                o = vig(t, k, op)
                for qn, post in comps:
                    u = post(o); res.append((round(seg_score(u), 2), base[:3], pn, k, op, qn, u))
res.sort(reverse=True)
seen = set()
for r in res:
    if r[-1] in seen: continue
    seen.add(r[-1]); print(r)
    if len(seen) >= 12: break
