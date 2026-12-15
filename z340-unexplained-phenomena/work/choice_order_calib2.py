"""Calibrate 'section 2 enciphered before section 1' with a generator that has section-specific rule strengths."""
import numpy as np, os, sys, json
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
import choice_model as cm
FE = ['same_row', 'row_above', 'row_below', 'lru', 'mru']; IDX = [cm.FEATS.index(f) for f in FE]
rows = lambda rr: [r * 17 + c for r in rr for c in range(17)]
ORD = {'a': (rows(range(20)), ()), 'b': (rows(range(20)), (153,)), 'c': (rows(list(range(9, 20)) + list(range(9))), ()),
       'c2': (rows(list(range(9, 18)) + list(range(9)) + [18, 19]), ())}
def split_ev(sym, order, resets=()):
    ev = cm.events(sym, order, resets); cells = [p for p in order if len(z.HOMS[z.P[p]]) >= 2]
    return [(np.hstack([X[:, IDX] * (p < 153), X[:, IDX] * (p >= 153)]).astype(float), c, ids) for (X, c, ids), p in zip(ev, cells)]
def fit(sym, key):
    o, rs = ORD[key]; e = split_ev(sym, o, rs); nf = e[0][0].shape[1]
    r = minimize(cm.nll, np.zeros(nf + len(cm.SYMS)), args=(e, nf, True), jac=True, method='L-BFGS-B')
    return -float(r.fun), r.x
def gen(order, b1, b2, alpha, rng):
    sym = [None] * 340; written = [False] * 340; last = {}; lastsym = {}
    for t, p in enumerate(order):
        l = z.P[p]; hs = z.HOMS[l]; r = p // 17
        if len(hs) == 1: x = hs[0]
        else:
            def ur(rr): return set() if rr < 0 or rr > 19 else {sym[q] for q in range(rr * 17, rr * 17 + 17) if written[q] and z.P[q] == l}
            a_, b_, c_ = ur(r), ur(r - 1), ur(r + 1)
            seen = [h for h in hs if h in last]; lru = min(seen, key=lambda h: last[h]) if len(seen) == len(hs) else None
            X = np.array([[h in a_, h in b_, h in c_, h == lru, h == lastsym.get(l)] for h in hs], float)
            u = X @ (b1 if p < 153 else b2) + np.array([alpha[cm.SID[h]] for h in hs])
            pr = np.exp(u - u.max()); pr /= pr.sum(); x = hs[rng.choice(len(hs), p=pr)]
        sym[p] = x; written[p] = True; last[x] = t; lastsym[l] = x
    return sym
real = {k: fit(list(z.C), k)[0] for k in ORD}
print('real', {k: round(v, 2) for k, v in real.items()})
rng = np.random.default_rng(71); NS = int(sys.argv[1]) if len(sys.argv) > 1 else 40
_, th = fit(list(z.C), 'a'); b1, b2, alpha = th[:5], th[5:10], th[10:]
d = {'c': [], 'c2': []}
for i in range(NS):
    s = gen(ORD['a'][0], b1, b2, alpha, rng)
    la = fit(s, 'a')[0]
    for k in d: d[k].append(fit(s, k)[0] - la)
out = dict(real={k: v - real['a'] for k, v in real.items()})
for k, v in d.items():
    v = np.array(v); out[k] = dict(mean=float(v.mean()), sd=float(v.std()), q95=float(np.quantile(v, .95)), p=float((v >= real[k] - real['a']).mean()))
print(out)
json.dump(out, open(os.path.join(z.HERE, '..', 'results', 'choice_order_calib2.json'), 'w'), indent=1)
