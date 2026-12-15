"""Does the homophone chosen for a letter depend on its plaintext neighbours (word habits such as THE, HE, HA)?
Statistic: sum over letters of the G-statistic of the table homophone x neighbouring letter."""
import numpy as np, os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, PL, perm_symbols
rng = np.random.default_rng(51)
N = 5000
SIM = perm_symbols(rng, N)
MOD = np.load(os.path.join(z.HERE, '..', 'results', 'model_sims.npy'))[:N]
O = z.PT_ORDER; PTI = z.PT_INDEX
multi = [i for i in range(len(set(PL.tolist()))) if len(set(CS[PL == i].tolist())) >= 2]
cells = [p for p in range(340) if PL[p] in multi]
def ctx(p, d):
    j = PTI[p] + d
    return PL[O[j]] if 0 <= j < 340 else -1
PREV = np.array([ctx(p, -1) for p in cells]); NEXT = np.array([ctx(p, +1) for p in cells]); LL = PL[cells]
def G(sym, nb):
    s = sym[cells]; g = 0.0
    for l in multi:
        m = LL == l
        t = collections.Counter(zip(s[m].tolist(), nb[m].tolist()))
        rs = collections.Counter(s[m].tolist()); cs = collections.Counter(nb[m].tolist()); n = m.sum()
        for (a, b), o in t.items():
            g += 2 * o * np.log(o * n / (rs[a] * cs[b]))
    return g
res = {}
for name, nb in (('previous plaintext letter', PREV), ('next plaintext letter', NEXT)):
    obs = G(CS, nb)
    sc = np.array([G(SIM[i], nb) for i in range(2000)]); sm = np.array([G(MOD[i], nb) for i in range(2000)])
    res[name] = dict(G=float(obs), cond_mean=float(sc.mean()), p_cond=float((sc >= obs).mean()), model_mean=float(sm.mean()), p_model=float((sm >= obs).mean()))
    print(name, res[name])
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'context.json'), 'w'), indent=1)
