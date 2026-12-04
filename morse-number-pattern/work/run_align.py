import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from lm import *
from data import NUMBERS
t = NUMBERS.split()
SPACE = {0: '24', 1: '14', 2: '440'}
lm = LM(corpus())
def build(D):
    seq, labels = [], {}
    for i, x in enumerate(t):
        if x == SPACE[i % 3]: seq.append(0); continue
        if len(x) == 3: continue          # drop punctuation tokens 435/448
        lab = (int(x) + D[i % 3]) % 100 if D[i % 3] is not None else (i % 3, x)
        seq.append(labels.setdefault(lab, len(labels) + 1))
    return seq, labels
d2s = sys.argv[1].split(',')
for d2 in d2s:
    D = [0, 10, int(d2)] if d2 != 'N' else [0, None, None]
    seq, labels = build(D)
    res = sorted((anneal(lm, seq, 20000, s) for s in range(int(sys.argv[2]))), key=lambda r: -r[0])
    print(d2, len(labels), [(round(r[0], 1), text(seq, r[1])) for r in res[:3]])
