"""Row rule vs sliding-window rule: add a 'used for this letter in the previous 16 cells written' feature."""
import numpy as np, os, sys, json
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
import choice_model as cm
LET = z.P; HOMS = z.HOMS
def events(sym, order, extra):
    base = cm.events(sym, order)
    pos = {p: t for t, p in enumerate(order)}
    out = []; k = 0
    for t, p in enumerate(order):
        l = LET[p]
        if len(HOMS[l]) < 2: continue
        X, c, ids = base[k]; k += 1
        prev = order[max(0, t - 16):t]
        win = {sym[q] for q in prev if LET[q] == l}
        r = p // 17
        colab = {sym[q] for q in (p - 17, p - 34) if q >= 0 and pos[q] < t and LET[q] == l}
        cols = []
        if 'win16' in extra: cols.append([h in win for h in HOMS[l]])
        if 'col_above2' in extra: cols.append([h in colab for h in HOMS[l]])
        X2 = np.hstack([X, np.array(cols, float).T]) if cols else X
        out.append((X2, c, ids))
    return out
def fit(extra):
    ev = events(list(z.C), list(range(340)), extra)
    nf = ev[0][0].shape[1]
    r = minimize(cm.nll, np.zeros(nf + len(cm.SYMS)), args=(ev, nf, True), jac=True, method='L-BFGS-B')
    return -float(r.fun), dict(zip(cm.FEATS + extra, np.round(r.x[:nf], 2).tolist()))
res = {}
for extra in ([], ['win16'], ['col_above2'], ['win16', 'col_above2']):
    ll, co = fit(extra); res['+'.join(extra) or 'base'] = dict(ll=ll, coef=co); print(extra, round(ll, 2), co)
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'choice_window.json'), 'w'), indent=1)
