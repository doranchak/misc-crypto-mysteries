# Dictionary coverage (letters inside words of >=4 letters, greedy longest match) of best solver decodes; numbers only
import os, glob, json
HERE = os.path.dirname(os.path.abspath(__file__))
words = set(l.split('\t')[0] for l in open(os.path.join(HERE, 'corpus', 'count_1w_top30k.txt')) if len(l.split('\t')[0]) >= 4)
def cov(t):
    i = 0; c = 0
    while i < len(t):
        for L in range(min(14, len(t) - i), 3, -1):
            if t[i:i + L] in words: c += L; i += L; break
        else: i += 1
    return c / len(t)
res = {}
for f in sorted(glob.glob(os.path.join(HERE, '..', 'results', 'solver', '*.out'))):
    tag = os.path.basename(f)[:-4]
    best = max((l.split() for l in open(f)), key=lambda v: float(v[0]))
    res[tag] = dict(score=float(best[0]), coverage=round(cov(best[2]), 3))
for k, v in res.items():
    if k.startswith(('A_', 'order_forward', 'cal_', 'calnull_')) or 'null' not in k: print(k, v)
json.dump(res, open(os.path.join(HERE, '..', 'results', 'coverage.json'), 'w'), indent=1)
