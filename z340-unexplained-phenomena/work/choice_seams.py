"""Where do the residual cycles break? Compare continuous memory vs a reset at the section boundary vs
section 2(+3) written before section 1."""
import numpy as np, os, sys, json
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
import choice_model as cm
from choice_calib import generate
FE = cm.FEATS
def fitx(sym, order, resets=()):
    ev = cm.events(sym, order, resets)
    th0 = np.zeros(len(FE) + len(cm.SYMS))
    r = minimize(cm.nll, th0, args=(ev, len(FE), True), jac=True, method='L-BFGS-B')
    return -float(r.fun), dict(zip(FE, np.round(r.x[:len(FE)], 2)))
rows = lambda rr: [r * 17 + c for r in rr for c in range(17)]
V = {
 'a: rows 1-20, continuous': (rows(range(20)), ()),
 'b: rows 1-20, memory reset at row 10': (rows(range(20)), (9 * 17,)),
 'b2: rows 1-20, reset at rows 10 and 19': (rows(range(20)), (9 * 17, 18 * 17)),
 'c: rows 10-20 then 1-9, continuous': (rows(list(range(9, 20)) + list(range(9))), ()),
 'c2: rows 10-18, 1-9, 19-20 continuous': (rows(list(range(9, 18)) + list(range(9)) + [18, 19]), ()),
 'd: rows 1-9 then 19-20 then 10-18': (rows(list(range(9)) + [18, 19] + list(range(9, 18))), ()),
}
res = {}
for k, (o, rs) in V.items():
    ll, co = fitx(list(z.C), o, rs); res[k] = dict(ll=ll, coef={a: float(b) for a, b in co.items()})
    print(f'{k:42s} LL={ll:.1f} {co}')
# calibration: generate under (b) [reset at row 10, normal order] and under (c); compare LL(c)-LL(b)
rng = np.random.default_rng(21)
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
out = {}
for gk in ('b: rows 1-20, memory reset at row 10', 'c: rows 10-20 then 1-9, continuous'):
    o, rs = V[gk]
    ev = cm.events(list(z.C), o, rs)
    r = minimize(cm.nll, np.zeros(len(FE) + len(cm.SYMS)), args=(ev, len(FE), True), jac=True, method='L-BFGS-B')
    beta, alpha = r.x[:len(FE)], r.x[len(FE):]
    d = []
    for i in range(NS):
        # generator with reset: emulate by generating two independent sections in sequence
        if gk.startswith('b'):
            s1 = generate(o, beta, FE, alpha, rng)  # approximate: generate continuous then...
        s = generate(o, beta, FE, alpha, rng)
        d.append(fitx(s, V['c: rows 10-20 then 1-9, continuous'][0])[0] - fitx(s, V['b: rows 1-20, memory reset at row 10'][0], V['b: rows 1-20, memory reset at row 10'][1])[0])
    out[gk] = dict(mean=float(np.mean(d)), sd=float(np.std(d)), q95=float(np.quantile(d, .95)), q05=float(np.quantile(d, .05)))
    print('generator', gk, 'LL(c)-LL(b):', out[gk])
res['calib_c_minus_b'] = out
res['real_c_minus_b'] = res['c: rows 10-20 then 1-9, continuous']['ll'] - res['b: rows 1-20, memory reset at row 10']['ll']
print('real LL(c)-LL(b) =', round(res['real_c_minus_b'], 2))
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'choice_seams.json'), 'w'), indent=1)
