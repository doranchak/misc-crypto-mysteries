"""Challenge 12 first word, retry of 26 December 2026."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import json, sys, math
R = json.load(open(os.path.join(ROOT, 'results', 'results.json'))); r = R['12']
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
v0 = [A.index(c) for c in r['first_word']]       # 0-based 0..17
W = set()
for line in open(os.path.join(HERE, 'data', 'count_1w_top50k.txt')):
    w, c = line.split()
    if len(w) == 6 and int(c) > 200000: W.add(w.upper())
plain_rows = [r['spiral_plain'][i*18:(i+1)*18] for i in range(18)]
forms = {'square_atbash': r['square_atbash'], 'square': r['square'], 'out_rows': r['out_rows'], 'plain_rows': plain_rows}
def orients(g):
    G = [list(x) for x in g]
    for t in range(8):
        yield t, G
        if t == 3: G = [list(x) for x in zip(*g)]
        else: G = [list(x) for x in zip(*G[::-1])]
KEYS = "BINGO OGNIB SECRET TERCES ENIGMA AMGINE VIGNERE REVERSE SHESHACH NAGASAKI FATMAN BLOOD TEAPOT".split()
hits = []
for k in KEYS:
    kv = [A.index(c) for c in k]
    for mod in (18, 26):
        for op in ('dec', 'enc', 'beau'):
            for off in range(len(k)):
                vals = []
                for i, x in enumerate(v0):
                    y = kv[(i + off) % len(k)]
                    z = {'dec': x - y, 'enc': x + y, 'beau': y - x}[op] % mod
                    vals.append(z)
                if max(vals) > 17: continue
                pairs = [(vals[i], vals[i+1]) for i in range(0, 12, 2)]
                for name, g in forms.items():
                    for t, G in orients(g):
                        s = ''.join(G[a][b] for a, b in pairs)
                        if s in W: hits.append((k, mod, op, off, name, t, s))
                        rs = ''.join(G[b][a] for a, b in pairs)
print(len(hits))
for h in hits: print(h)
