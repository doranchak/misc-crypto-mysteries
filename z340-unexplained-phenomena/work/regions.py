"""Symbols that avoid a band of rows: is it more than the plaintext + key imply?"""
import numpy as np, os, sys, json
from math import comb, log
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, PL, perm_symbols, SYMS, LET, GROUPS
rng = np.random.default_rng(3)
NS = 20000
SIM = perm_symbols(rng, NS)
R = np.arange(340) // 17
PTI = np.array(z.PT_INDEX); RU = PTI // 17      # row in the untransposed (plaintext-order) grid
VIDEO_CT = list(')13:>CHPWk')
VIDEO_UT = None  # filled below from the frame (12:16)
def avoiders(symarr, rowarr, band):
    inb = np.isin(rowarr, band)
    out = []
    for s in range(len(SYMS)):
        m = symarr == s
        if m.sum() >= 2 and not (m & inb).any(): out.append(s)
    return out
def score(symarr, rowarr, band):
    """sum of -log P(avoid) over symbols (n>=2) absent from band, P under within-letter permutation"""
    inb = np.isin(rowarr, band)
    sc = 0.0; k = 0
    for li, g in enumerate(GROUPS):
        NL = len(g); mL = int(inb[g].sum())
        for s in set(symarr[g].tolist()):
            n = int((symarr[g] == s).sum())
            if n < 2: continue
            if not (inb[g] & (symarr[g] == s)).any():
                p = comb(NL - mL, n) / comb(NL, n)
                if p < 1: sc += -log(p); k += 1
    return sc, k
def sim_scores(rowarr, band, n=4000):
    return np.array([score(SIM[i], rowarr, band) for i in range(n)])
res = {}
print('video set (cipher):', [(s, z.C.count(s), z.KEY[s]) for s in VIDEO_CT])
print('their rows:', {s: sorted(set(i // 17 + 1 for i, x in enumerate(z.C) if x == s)) for s in VIDEO_CT})
for name, rowarr in (('cipher grid', R), ('untransposed grid', RU)):
    band = list(range(6, 14))   # rows 7-14 (1-based)
    av = avoiders(CS, rowarr, band)
    sc, k = score(CS, rowarr, band)
    ss = sim_scores(rowarr, band)
    cnt = np.array([len(avoiders(SIM[i], rowarr, band)) for i in range(4000)])
    # letters (plaintext) that avoid the band entirely
    let_av = [l for li, l in enumerate(LET) if len(GROUPS[li]) >= 2 and not np.isin(rowarr[GROUPS[li]], band).any()]
    # look-elsewhere: best band over all contiguous bands of width 4..12
    def best(symarr):
        b = 0
        for w in range(4, 13):
            for st in range(0, 20 - w + 1):
                b = max(b, score(symarr, rowarr, list(range(st, st + w)))[0])
        return b
    obs_best = best(CS)
    sim_best = np.array([best(SIM[i]) for i in range(300)])
    res[name] = dict(band='rows 7-14', avoiders=[SYMS[s] for s in av], n_avoiders=len(av), score=sc,
                     null_n_avoiders_mean=float(cnt.mean()), p_n_avoiders=float((cnt >= len(av)).mean()),
                     p_score=float((ss[:, 0] >= sc).mean()), letters_absent_from_band=let_av,
                     best_band_score=obs_best, p_best_band=float((sim_best >= obs_best).mean()))
    print(name, json.dumps(res[name]))
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'regions.json'), 'w'), indent=1)
