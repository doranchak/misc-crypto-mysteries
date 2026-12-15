"""Parametric bootstrap: generate Z340-like encipherments from the fitted choice model in a known writing order,
then ask which order the likelihood prefers. Calibrates the order comparison and the LRU coefficient."""
import numpy as np, os, sys, json, random
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
import choice_model as cm
LET = z.P; HOMS = z.HOMS; SID = cm.SID

def fit_full(sym, order, feats):
    idx = [cm.FEATS.index(f) for f in feats]
    ev = [(X[:, idx], c, ids) for X, c, ids in cm.events(sym, order)]
    nf = len(idx); th0 = np.zeros(nf + len(cm.SYMS))
    r = minimize(cm.nll, th0, args=(ev, nf, True), jac=True, method='L-BFGS-B')
    return -float(r.fun), r.x

def generate(order, beta, feats, alpha, rng):
    """sample a cipher sequentially in `order` using the conditional-logit model (beta on feats, alpha intercepts)."""
    sym = [None] * 340
    written = [False] * 340; last = {}; lastsym = {}; ctx = {}
    PTI, PTO = z.PT_INDEX, z.PT_ORDER
    fi = [cm.FEATS.index(f) for f in feats]
    for t, p in enumerate(order):
        l = LET[p]; hs = HOMS[l]; r = p // 17
        if len(hs) == 1:
            x = hs[0]
        else:
            def ur(rr):
                if rr < 0 or rr > 19: return set()
                return {sym[q] for q in range(rr * 17, rr * 17 + 17) if written[q] and LET[q] == l}
            a, b_, c_ = ur(r), ur(r - 1), ur(r + 1)
            seen = [h for h in hs if h in last]
            lru = min(seen, key=lambda h: last[h]) if len(seen) == len(hs) else None
            j = PTI[p]; key = (LET[PTO[j - 1]], l) if j > 0 else None
            prevb = ctx.get(key) if key else None
            X = np.array([[h in a, h in b_, h in c_, h == lru, h == lastsym.get(l), h == prevb] for h in hs], float)[:, fi]
            u = X @ beta + np.array([alpha[SID[h]] for h in hs])
            pr = np.exp(u - u.max()); pr /= pr.sum()
            x = hs[rng.choice(len(hs), p=pr)]
        sym[p] = x; written[p] = True; last[x] = t; lastsym[l] = x
        j = PTI[p]
        if j > 0 and written[PTO[j - 1]]: ctx[(LET[PTO[j - 1]], l)] = x
        if j < 339 and written[PTO[j + 1]]: q = PTO[j + 1]; ctx[(l, LET[q])] = sym[q]
    return sym

if __name__ == '__main__':
    NS = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    rng = np.random.default_rng(11)
    FE = cm.FEATS
    cand = ['cipher rows (L→R, top→bottom)', 'cipher rows reversed (bottom→top, R→L)', 'plaintext order (knight path)',
            'rows 10–20 then 1–9', 'cipher columns', 'triangle grid rows (row r from col 2r)']
    real = {o: fit_full(list(z.C), cm.ORDERS[o], FE)[0] for o in cand}
    print('real LL', {k[:20]: round(v, 1) for k, v in real.items()})
    out = {'real': real, 'gen': {}}
    for gname in ('cipher rows (L→R, top→bottom)', 'plaintext order (knight path)', 'rows 10–20 then 1–9'):
        # generating model: rows-only features (no cycling), fitted to the real cipher in that order
        feats = ['same_row', 'row_above', 'row_below']
        ll, th = fit_full(list(z.C), cm.ORDERS[gname], feats)
        beta, alpha = th[:3], th[3:]
        wins = {o: 0 for o in cand}; lrus = []; diffs = []
        for i in range(NS):
            s = generate(cm.ORDERS[gname], beta, feats, alpha, rng)
            lls = {o: fit_full(s, cm.ORDERS[o], FE)[0] for o in cand}
            wins[max(lls, key=lls.get)] += 1
            _, thr = fit_full(s, cm.ORDERS['cipher rows (L→R, top→bottom)'], FE)
            lrus.append(float(thr[FE.index('lru')]))
            diffs.append(lls['rows 10–20 then 1–9'] - lls['cipher rows (L→R, top→bottom)'])
        out['gen'][gname] = dict(wins=wins, lru_coef_rowmajor_mean=float(np.mean(lrus)), lru_coef_sd=float(np.std(lrus)),
                                 d_rows10_minus_rows=dict(mean=float(np.mean(diffs)), sd=float(np.std(diffs)), q95=float(np.quantile(diffs, .95))))
        print(gname, out['gen'][gname], flush=True)
    json.dump(out, open(os.path.join(z.HERE, '..', 'results', 'choice_calib.json'), 'w'), indent=1)
