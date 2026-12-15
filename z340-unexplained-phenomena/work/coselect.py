"""Homophone co-selection by relation: for pairs of same-letter cells in a given geometric relation,
count how often they carry the same symbol; compare with the within-letter permutation null."""
import numpy as np, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, PL, perm_symbols
NS = 20000
rng = np.random.default_rng(1)
SIM = perm_symbols(rng, NS)
PTI = np.array(z.PT_INDEX)
R = np.arange(340) // 17; Cc = np.arange(340) % 17

def stat(pairs):
    if not pairs: return None
    i = np.array([a for a, b in pairs]); j = np.array([b for a, b in pairs])
    obs = int((CS[i] == CS[j]).sum())
    sims = (SIM[:, i] == SIM[:, j]).sum(axis=1)
    mu, sd = sims.mean(), sims.std()
    p_hi = (sims >= obs).mean(); p_lo = (sims <= obs).mean()
    return dict(n=len(pairs), obs=obs, mean=round(float(mu), 3), sd=round(float(sd), 3),
                z=round(float((obs - mu) / sd), 2) if sd > 0 else 0, p_hi=float(p_hi), p_lo=float(p_lo))

def same_letter_pairs(cond):
    out = []
    for a in range(340):
        for b in range(a + 1, 340):
            if PL[a] == PL[b] and cond(a, b): out.append((a, b))
    return out

res = {}
# plaintext distance (all sections)
res['pt_dist'] = {}
for d in range(1, 60):
    pairs = [(a, b) for a in range(340) for b in range(340) if PTI[b] - PTI[a] == d and PL[a] == PL[b]]
    res['pt_dist'][d] = stat(pairs)
# cipher linear distance (Kasiski)
res['ct_dist'] = {}
for d in range(1, 120):
    pairs = [(a, a + d) for a in range(340 - d) if PL[a] == PL[a + d]]
    res['ct_dist'][d] = stat(pairs)
# 2D offsets
res['ct_2d'] = {}
for dr in range(0, 8):
    for dc in range(-16, 17):
        if dr == 0 and dc <= 0: continue
        pairs = [(a, (R[a] + dr) * 17 + Cc[a] + dc) for a in range(340)
                 if 0 <= R[a] + dr < 20 and 0 <= Cc[a] + dc < 17 and PL[a] == PL[(R[a] + dr) * 17 + Cc[a] + dc]]
        res['ct_2d'][f'{dr},{dc}'] = stat(pairs)
# aggregate relations
agg = {
 'same row': lambda a, b: R[a] == R[b],
 'same column': lambda a, b: Cc[a] == Cc[b],
 'same anti-diagonal (r+c)': lambda a, b: R[a] + Cc[a] == R[b] + Cc[b],
 'same diagonal (r-c)': lambda a, b: R[a] - Cc[a] == R[b] - Cc[b],
 'same r+c parity': lambda a, b: (R[a] + Cc[a]) % 2 == (R[b] + Cc[b]) % 2,
 'same anti-diag, |dr|<=3': lambda a, b: R[a] + Cc[a] == R[b] + Cc[b] and abs(R[a] - R[b]) <= 3,
 'same diag, |dr|<=3': lambda a, b: R[a] - Cc[a] == R[b] - Cc[b] and abs(R[a] - R[b]) <= 3,
 'same row, |dc|<=8': lambda a, b: R[a] == R[b] and abs(Cc[a] - Cc[b]) <= 8,
 'same col, |dr|<=3': lambda a, b: Cc[a] == Cc[b] and abs(R[a] - R[b]) <= 3,
 'pt dist <=17': lambda a, b: abs(PTI[a] - PTI[b]) <= 17,
 'pt dist multiple of 26 (<=78)': lambda a, b: abs(PTI[a] - PTI[b]) in (26, 52, 78),
}
res['agg'] = {k: stat(same_letter_pairs(f)) for k, f in agg.items()}
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'coselect.json'), 'w'), indent=1)
for k, v in res['agg'].items(): print(f'{k:32s}', v)
print('--- plaintext distances with |z|>=2.5')
for d, v in res['pt_dist'].items():
    if v and abs(v['z']) >= 2.5: print(d, v)
print('--- cipher linear distances with |z|>=2.5')
for d, v in res['ct_dist'].items():
    if v and abs(v['z']) >= 2.5: print(d, v)
print('--- 2D offsets with |z|>=2.8')
for d, v in res['ct_2d'].items():
    if v and abs(v['z']) >= 2.8: print(d, v)
