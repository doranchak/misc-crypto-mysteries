"""Small extra checks: columns of the centred on-screen layout; cyclic rotations of each word."""
import sys, json; sys.path.insert(0, '.')
from common import *
import numpy as np, random, gzip
lines = ['GRYNIX', 'ERNUM QUEY KI', 'SKEBOW REDNIM', 'U OS DEY', 'WEFNA ENOCARN', 'AQUANTANA']
W = max(map(len, lines))
grid = []
for l in lines:
    pad = (W - len(l)) // 2; grid.append((' ' * pad + l).ljust(W))
cols = [''.join(g[j] for g in grid).replace(' ', '') for j in range(W)]
NG = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz')
T = np.frombuffer(gzip.open(NG).read(), dtype=np.uint8).astype(np.float32)
def sc(s):
    c = [A.index(x) for x in s]; return float(np.mean([T[((((c[i]*26+c[i+1])*26+c[i+2])*26+c[i+3])*26+c[i+4])] for i in range(len(c)-4)]))
out = {}
for name, s in (('columns top-down', ''.join(cols)), ('columns bottom-up', ''.join(c[::-1] for c in cols)),
                ('columns right-to-left', ''.join(cols[::-1]))):
    out[name] = dict(text=s, score=sc(s)); print(name, round(sc(s), 1))
ws = wordset()
rot = {w: [w[i:] + w[:i] for i in range(1, len(w)) if (w[i:] + w[:i]) in ws] for w in CT_WORDS}
print('rotations that are dictionary words:', {k: v for k, v in rot.items() if v})
out['rotations'] = rot
json.dump(out, open('out_extras.json', 'w'), indent=1)
