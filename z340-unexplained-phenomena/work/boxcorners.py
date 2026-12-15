"""'Box corners': a corner symbol with one vertical and one horizontal neighbour (L-tromino), repeated elsewhere
in any orientation. Count repeated L-trominoes in the cipher vs random homophones given the plaintext."""
import numpy as np, os, sys, json, itertools, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, perm_symbols
rng = np.random.default_rng(81)
SIM = perm_symbols(rng, 5000)
pl = []
for r in range(20):
    for c in range(17):
        for dv in (-1, 1):
            for dh in (-1, 1):
                if 0 <= r + dv < 20 and 0 <= c + dh < 17:
                    pl.append((r * 17 + c, (r + dv) * 17 + c, r * 17 + c + dh))
PL = np.array(pl)
def count(s):
    t = collections.Counter(map(tuple, s[PL].tolist()))
    return sum(v * (v - 1) // 2 for v in t.values())
obs = count(CS); sims = np.array([count(SIM[i]) for i in range(5000)])
lt = collections.Counter(tuple(z.P[i] for i in t) for t in pl)
res = dict(obs=obs, cond_mean=float(sims.mean()), p=float((sims >= obs).mean()), letter_level_pairs=sum(v * (v - 1) // 2 for v in lt.values()))
# the video's box corner pair: (5,8)*,(4,8)|,(5,7)-  and (18,13)*,(19,13)|,(18,14)-  (0-based)
a = (5 * 17 + 8, 4 * 17 + 8, 5 * 17 + 7); b = (18 * 17 + 13, 19 * 17 + 13, 18 * 17 + 14)
res['video_pair_symbols'] = [''.join(z.C[i] for i in a), ''.join(z.C[i] for i in b)]
res['video_pair_letters'] = [''.join(z.P[i] for i in a), ''.join(z.P[i] for i in b)]
print(res)
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'boxcorners.json'), 'w'), indent=1)
