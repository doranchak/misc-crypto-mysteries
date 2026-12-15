"""Pre-solution view: full shuffles of all 340 symbols (what forum shuffle tests used)."""
import numpy as np, os, sys, json
from math import comb, log
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS
rng = np.random.default_rng(4)
R = np.arange(340) // 17
PTI = np.array(z.PT_INDEX); RU = PTI // 17
def nav(symarr, rowarr, band):
    inb = np.isin(rowarr, band); k = 0; sc = 0.0
    m = int(inb.sum())
    for s in np.unique(symarr):
        msk = symarr == s; n = int(msk.sum())
        if n >= 2 and not (msk & inb).any():
            k += 1; sc += -log(comb(340 - m, n) / comb(340, n))
    return k, sc
def best(symarr, rowarr):
    b = (0, 0.0, None)
    for w in range(4, 13):
        for st in range(0, 20 - w + 1):
            k, sc = nav(symarr, rowarr, list(range(st, st + w)))
            if sc > b[1]: b = (k, sc, (st + 1, st + w))
    return b
out = {}
for name, rowarr in (('cipher grid', R), ('untransposed grid', RU)):
    k, sc = nav(CS, rowarr, list(range(6, 14)))
    sims = [nav(rng.permutation(CS), rowarr, list(range(6, 14))) for _ in range(20000)]
    ks = np.array([s[0] for s in sims]); scs = np.array([s[1] for s in sims])
    ob = best(CS, rowarr)
    sb = np.array([best(rng.permutation(CS), rowarr)[1] for _ in range(1000)])
    out[name] = dict(n_avoid_rows7_14=k, null_mean=float(ks.mean()), p_count=float((ks >= k).mean()), p_score=float((scs >= sc).mean()),
                     best_band=ob[2], best_band_n=ob[0], p_best_band=float((sb >= ob[1]).mean()))
    print(name, out[name])
json.dump(out, open(os.path.join(z.HERE, '..', 'results', 'regions_uncond.json'), 'w'), indent=1)
