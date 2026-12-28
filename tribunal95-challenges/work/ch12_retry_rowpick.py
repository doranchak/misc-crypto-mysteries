"""Challenge 12 first word, retry of 26 December 2026."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import json, sys
sys.path.insert(0, HERE)
from common import qscore
R = json.load(open(os.path.join(ROOT, 'results', 'results.json'))); r = R['12']
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
v = [A.index(c) + 1 for c in r['first_word']]
plain_rows = [r['spiral_plain'][i*18:(i+1)*18] for i in range(18)]
forms = {'out_rows': r['out_rows'], 'square': r['square'], 'square_atbash': r['square_atbash'], 'plain_rows': plain_rows,
         'atb_out_rows': [''.join(A[25-A.index(c)] if c in A else c for c in row) for row in r['out_rows']]}
def orients(g):
    G = [list(x) for x in g]
    for t in range(8):
        yield t, G
        if t == 3: G = [list(x) for x in zip(*g)]
        else: G = [list(x) for x in zip(*G[::-1])]
res = []
for name, g in forms.items():
    for t, G in orients(g):
        for off in range(7):
            for vv, tag in ((v, 'v'), (v[::-1], 'vrev')):
                s = ''.join(G[i+off][vv[i]-1] for i in range(12))
                if s.isalpha(): res.append((qscore(s), name, t, off, tag, s))
res.sort(reverse=True)
for x in res[:15]: print(round(x[0], 2), *x[1:])
