#!/usr/bin/env python3
"""Test whether the u-heavy leaves are the a-heavy style with a vowel substitution.
Train a trigram model on the a-era diagonal leaves (29a-40b minus u-heavy 29a-30b) + grid leaves;
for each u-heavy leaf, score all 720 permutations of the vowel set {a,e,i,o,u,y} (v kept as consonant-ish
letter) and report the best permutation and its gain. Prints scores only."""
import itertools, json, sys, math, collections
sys.path.insert(0, sys.argv[3])
from analyze import Tri
D = json.load(open(sys.argv[1]))
L = {l['id']: l for l in D['leaves']}
low = lambda s: ''.join(ch for ch in s.lower() if ch.isalpha())
train_ids = [l['id'] for l in D['leaves'] if l['layout'] in ('grid', 'diagonal')]
def ushare(l): t = low(l['text']); return t.count('u') / len(t)
train = [i for i in train_ids if ushare(L[i]) < 0.01]
ALPHA = 'abcdefghiklmnopqrstuvxyz'
class T2(Tri):
    def __init__(self, text):
        super().__init__(text); self.V = len(ALPHA)
m = T2(''.join(low(L[i]['text']) for i in train))
V = 'aeiouy'
out = []
for lid in [l['id'] for l in D['leaves'] if ushare(l) >= 0.03]:
    t = low(L[lid]['text'])
    base = m.xent(t)
    best = (base, 'aeiouy')
    for p in itertools.permutations(V):
        tr = str.maketrans(V, ''.join(p))
        x = m.xent(t.translate(tr))
        if x < best[0]:
            best = (x, ''.join(p))
    # simple u->a only
    ua = m.xent(t.translate(str.maketrans({'u': 'a', 'a': 'u'})))
    out.append((lid, round(ushare(L[lid]) * 100, 1), round(base, 3), round(ua, 3), round(best[0], 3), 'aeiouy->' + best[1]))
    print(*out[-1])
ref = [round(m.xent(low(L[i]['text'])), 3) for i in ('l31a', 'l33a', 'l35a', 'l37b', 'l39b')]
print('reference a-era leaves (in training set):', ref)
json.dump(out, open(sys.argv[2], 'w'))
