"""Ciphertext statistics: frequencies, IC, periodic IC, Kasiski repeats."""
import sys, os, collections, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cipher import CT, A
def ic(s):
    n = len(s); c = collections.Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else 0
out = {}
freq = collections.Counter(CT)
out['length'] = len(CT)
out['freq'] = {k: freq[k] for k in A}
out['ic'] = round(ic(CT), 4)
# periodic IC (mean column IC); compare with shuffles to get a z-score
per = {}
random.seed(1)
for p in range(1, 21):
    cols = [CT[i::p] for i in range(p)]
    v = sum(ic(c) * len(c) for c in cols if len(c) > 1) / sum(len(c) for c in cols if len(c) > 1)
    sh = []
    for _ in range(2000):
        s = list(CT); random.shuffle(s); s = ''.join(s)
        cs = [s[i::p] for i in range(p)]
        sh.append(sum(ic(c) * len(c) for c in cs if len(c) > 1) / sum(len(c) for c in cs if len(c) > 1))
    m = sum(sh) / len(sh); sd = (sum((x - m) ** 2 for x in sh) / len(sh)) ** .5
    per[p] = (round(v, 4), round((v - m) / sd, 2))
out['periodic_ic'] = per
# Kasiski: repeated n-grams (n>=3) and distances
reps = {}
for n in (3, 4, 5):
    pos = collections.defaultdict(list)
    for i in range(len(CT) - n + 1): pos[CT[i:i + n]].append(i)
    for g, ps in pos.items():
        if len(ps) > 1: reps[g] = ps
out['repeats'] = {g: [ps, [b - a for a, b in zip(ps, ps[1:])]] for g, ps in reps.items()}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'stats.json'), 'w'), indent=1)
print('len', out['length'], 'IC', out['ic'], '(German plaintext ~0.076, random 0.0385)')
print('freq', ' '.join(f'{k}{v}' for k, v in out['freq'].items() if v))
print('periodic IC (value, z vs 2000 shuffles):')
for p, (v, z) in per.items(): print(f'  p={p:2d} IC={v:.4f} z={z:+.2f}')
print('repeats', out['repeats'])
