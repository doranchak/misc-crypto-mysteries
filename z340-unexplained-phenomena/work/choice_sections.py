"""Was section 1 enciphered more strictly than sections 2-3? Shared symbol intercepts, section-specific rule
coefficients; likelihood-ratio test + parametric bootstrap."""
import numpy as np, os, sys, json
from scipy.optimize import minimize
from scipy.stats import chi2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
import choice_model as cm
from choice_calib import generate
FE = ['same_row', 'row_above', 'lru', 'mru']
IDX = [cm.FEATS.index(f) for f in FE]
def evs(sym, split):
    ev = cm.events(sym, list(range(340)))
    cells = [p for p in range(340) if len(z.HOMS[z.P[p]]) >= 2]
    out = []
    for (X, c, ids), p in zip(ev, cells):
        X = X[:, IDX]
        if split:
            s1 = 1.0 if p < 153 else 0.0
            X = np.hstack([X * s1, X * (1 - s1)])
        out.append((X, c, ids))
    return out
def fit(sym, split):
    e = evs(sym, split); nf = e[0][0].shape[1]
    r = minimize(cm.nll, np.zeros(nf + len(cm.SYMS)), args=(e, nf, True), jac=True, method='L-BFGS-B')
    return -float(r.fun), r.x
ll0, th0 = fit(list(z.C), False); ll1, th1 = fit(list(z.C), True)
lr = 2 * (ll1 - ll0)
res = dict(pooled=dict(ll=ll0, coef=dict(zip(FE, np.round(th0[:4], 2).tolist()))),
           split=dict(ll=ll1, sec1=dict(zip(FE, np.round(th1[:4], 2).tolist())), sec23=dict(zip(FE, np.round(th1[4:8], 2).tolist()))),
           LR=lr, p_chi2_df4=float(chi2.sf(lr, 4)))
print(res)
# bootstrap: generate from pooled model, compute LR
rng = np.random.default_rng(61)
beta = np.zeros(len(cm.FEATS)); beta[IDX] = th0[:4]
lrs = []
for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 40):
    s = generate(list(range(340)), beta, cm.FEATS, th0[4:], rng)
    a, _ = fit(s, False); b, _ = fit(s, True); lrs.append(2 * (b - a))
res['boot_LR'] = dict(mean=float(np.mean(lrs)), q95=float(np.quantile(lrs, .95)), p=float((np.array(lrs) >= lr).mean()))
print(res['boot_LR'])
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'choice_sections.json'), 'w'), indent=1)
