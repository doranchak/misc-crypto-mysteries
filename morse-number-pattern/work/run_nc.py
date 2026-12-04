# no-carry (digit-wise) alignment of column 2 onto column 0: tens -dr, units +dc (mod 10 each)
import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from glm import *
from data import NUMBERS
t = NUMBERS.split()
SPACE = {0: '24', 1: '14', 2: '440'}
lang = sys.argv[1]; lm = LM(lang)
def al(x, j, dr, dc):
    v = int(x) % 100
    if j == 0: return v
    if j == 1: return ((v // 10 + 1) % 10) * 10 + v % 10
    return ((v // 10 + dr) % 10) * 10 + (v % 10 + dc) % 10
for dr, dc in [(-3, 4), (-2, 4), (-4, 4)]:
    seq, labels = [], {}
    for i, x in enumerate(t):
        if x == SPACE[i % 3]: seq.append(0); continue
        if len(x) == 3: continue
        seq.append(labels.setdefault(al(x, i % 3, dr, dc), len(labels) + 1))
    res = sorted((anneal(lm, seq, 15000, s) for s in range(int(sys.argv[2]))), key=lambda r: -r[0])
    print(dr, dc, len(labels), [(round(r[0], 1), text(lm, seq, r[1])) for r in res[:2]], flush=True)
