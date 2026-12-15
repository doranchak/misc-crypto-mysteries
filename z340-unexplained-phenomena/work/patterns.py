"""Were repeated letter patterns in Zodiac's transposed plaintext grid preserved more often than random
homophone choice predicts? (tests the 'he highlighted the pivots on purpose' idea in general form)"""
import numpy as np, os, sys, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, PL, perm_symbols
from pivots import find_pivots
rng = np.random.default_rng(13)
SIM = perm_symbols(rng, 20000)
def shapes():
    """yield (name, list of cell tuples) for every placement of each shape"""
    out = {'horizontal trigram': [], 'vertical trigram': [], 'pivot arm 3': [], 'box corner (pivot arm 2)': []}
    for r in range(20):
        for c in range(17):
            if c + 2 < 17: out['horizontal trigram'].append((r * 17 + c, r * 17 + c + 1, r * 17 + c + 2))
            if r + 2 < 20: out['vertical trigram'].append((r * 17 + c, (r + 1) * 17 + c, (r + 2) * 17 + c))
    return out
def pairs_of_repeats(placements):
    """pairs of placements with identical letter strings (non-overlapping)"""
    by = {}
    for t in placements:
        by.setdefault(''.join(z.P[p] for p in t), []).append(t)
    prs = []
    for k, lst in by.items():
        for a, b in itertools.combinations(lst, 2):
            if not set(a) & set(b): prs.append((a, b))
    return prs
res = {}
sh = shapes()
for name in ('horizontal trigram', 'vertical trigram'):
    prs = pairs_of_repeats(sh[name])
    A = np.array([a for a, b in prs]); B = np.array([b for a, b in prs])
    obs = int((CS[A] == CS[B]).all(1).sum())
    sims = (SIM[:, A] == SIM[:, B]).all(2).sum(1)
    res[name] = dict(letter_repeats=len(prs), preserved=obs, expected=float(sims.mean()), p_hi=float((sims >= obs).mean()))
# pivot-shaped letter patterns (arm 3 and arm 2) in the transposed plaintext
for arm, name in ((3, 'pivot (arms of 3)'), (2, 'box corner (arms of 2)')):
    lp = find_pivots(z.P, armlen=arm)
    A = np.array([[x * 17 + y for x, y in p['arm1']] for p in lp]); B = np.array([[x * 17 + y for x, y in p['arm2']] for p in lp])
    obs = int((CS[A] == CS[B]).all(1).sum()) if len(lp) else 0
    sims = (SIM[:, A] == SIM[:, B]).all(2).sum(1) if len(lp) else np.zeros(1)
    res[name] = dict(letter_patterns=len(lp), preserved=obs, expected=float(sims.mean()), p_hi=float((sims >= obs).mean()),
                     p_all_preserved=float((sims >= len(lp)).mean()) if len(lp) else None)
    if arm == 2:
        res[name]['symbol_level_in_cipher'] = len(find_pivots(z.C, armlen=2))
for k, v in res.items(): print(k, v)
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'patterns.json'), 'w'), indent=1)
