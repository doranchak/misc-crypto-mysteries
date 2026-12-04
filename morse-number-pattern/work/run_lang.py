import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from glm import *
from data import NUMBERS
t = NUMBERS.split()
SPACE = {0: '24', 1: '14', 2: '440'}
lang = sys.argv[1]
lm = LM(lang)
def build(D):
    seq, labels = [], {}
    for i, x in enumerate(t):
        if x == SPACE[i % 3]: seq.append(0); continue
        if len(x) == 3: continue
        lab = (int(x) + D[i % 3]) % 100
        seq.append(labels.setdefault(lab, len(labels) + 1))
    return seq, labels
for d2 in sys.argv[2].split(','):
    seq, labels = build([0, 10, int(d2)])
    res = sorted((anneal(lm, seq, 15000, s) for s in range(int(sys.argv[3]))), key=lambda r: -r[0])
    print(d2, len(labels), [(round(r[0], 1), text(lm, seq, r[1])) for r in res[:2]], flush=True)
