"""Do repeated plaintext n-grams get the same symbols more often than random homophone choice allows?"""
import numpy as np, os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, PL, perm_symbols, SYMS
rng = np.random.default_rng(7)
SIM = perm_symbols(rng, 20000)
O = np.array(z.PT_ORDER)
def reps(symrows, n):
    # symrows: (k,340) in cipher order -> reorder to plaintext order and count repeated n-grams
    s = symrows[:, O]
    k = s.shape[0]; out = np.zeros(k, dtype=int)
    for i in range(k):
        c = collections.Counter(tuple(s[i, j:j + n]) for j in range(340 - n + 1))
        out[i] = sum(v - 1 for v in c.values() if v > 1)
    return out
res = {}
for n in (2, 3):
    obs = int(reps(CS[None, :], n)[0]); sims = reps(SIM[:5000], n)
    res[f'pt-order {n}-gram repeats'] = dict(obs=obs, mean=float(sims.mean()), sd=float(sims.std()), p_hi=float((sims >= obs).mean()))
# letter-pair-level: same plaintext bigram (adjacent in plaintext), same symbol pair
pairs = collections.defaultdict(list)
for j in range(339):
    a, b = O[j], O[j + 1]
    pairs[(z.P[a], z.P[b])].append((a, b))
occ = [(u, v) for lst in pairs.values() for u in lst for v in lst if u < v]
i1 = np.array([u[0] for u, v in occ]); i2 = np.array([u[1] for u, v in occ]); j1 = np.array([v[0] for u, v in occ]); j2 = np.array([v[1] for u, v in occ])
obs = int(((CS[i1] == CS[j1]) & (CS[i2] == CS[j2])).sum())
sims = ((SIM[:, i1] == SIM[:, j1]) & (SIM[:, i2] == SIM[:, j2])).sum(1)
res['same pt bigram -> same symbol pair (pairs of occurrences)'] = dict(n=len(occ), obs=obs, mean=float(sims.mean()), sd=float(sims.std()), z=float((obs - sims.mean()) / sims.std()), p_hi=float((sims >= obs).mean()))
# conditional: given first symbol equal, is the second symbol equal more often?
m = CS[i1] == CS[j1]
obs2 = int((CS[i2][m] == CS[j2][m]).sum()); res['given same 1st symbol, same 2nd'] = dict(n=int(m.sum()), obs=obs2)
# repeated words
words = 'IHOPEYOUAREHAVINGLOTSOFFUNINTRYINGTOCATCHME'
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'ptgrams.json'), 'w'), indent=1)
for k, v in res.items(): print(k, v)
