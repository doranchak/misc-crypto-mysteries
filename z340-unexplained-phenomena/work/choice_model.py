"""Conditional-logit model of Zodiac's homophone choices.
For a candidate writing order, each enciphered cell of a letter with >=2 homophones is a choice among that
letter's homophones; features describe what the encipherer had already written. Fit by maximum likelihood."""
import numpy as np, os, sys, json, itertools
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
LET = z.P; HOMS = z.HOMS
SYMS = sorted(z.KEY); SID = {s: i for i, s in enumerate(SYMS)}
PTI = z.PT_INDEX; PTO = z.PT_ORDER
FEATS = ['same_row', 'row_above', 'row_below', 'lru', 'mru', 'bigram_ctx']

def events(sym, order, resets=()):
    resets = set(resets)
    written = [False] * 340
    last = {}  # symbol -> time last used
    lastsym = {}  # letter -> last symbol
    ctx = {}  # (prev pt letter, letter) -> symbol used at most recent written occurrence
    ev = []
    for t, p in enumerate(order):
        if p in resets: last = {}; lastsym = {}
        l = LET[p]; hs = HOMS[l]; r = p // 17
        if len(hs) >= 2:
            def used_in_row(rr):
                if rr < 0 or rr > 19: return set()
                return {sym[q] for q in range(rr * 17, rr * 17 + 17) if written[q] and LET[q] == l}
            ur, ua, ub = used_in_row(r), used_in_row(r - 1), used_in_row(r + 1)
            seen = [h for h in hs if h in last]
            lru = min(seen, key=lambda h: last[h]) if len(seen) == len(hs) else None
            j = PTI[p]
            key = (LET[PTO[j - 1]], l) if j > 0 else None
            prevb = None
            if key is not None and key in ctx: prevb = ctx[key]
            X = np.array([[h in ur, h in ua, h in ub, h == lru, h == lastsym.get(l), h == prevb] for h in hs], dtype=float)
            ev.append((X, hs.index(sym[p]), [SID[h] for h in hs]))
        written[p] = True; last[sym[p]] = t; lastsym[l] = sym[p]
        j = PTI[p]
        if j > 0 and written[PTO[j - 1]]:
            ctx[(LET[PTO[j - 1]], l)] = sym[p]
        if j < 339 and written[PTO[j + 1]]:
            q = PTO[j + 1]; ctx[(l, LET[q])] = sym[q]
    return ev

def nll(theta, ev, nf, use_int):
    b = theta[:nf]; a = theta[nf:] if use_int else None
    tot = 0.0; g = np.zeros_like(theta)
    for X, c, ids in ev:
        u = X @ b
        if use_int: u = u + a[ids]
        u = u - u.max(); e = np.exp(u); pr = e / e.sum()
        tot -= np.log(pr[c])
        g[:nf] -= X[c] - pr @ X
        if use_int:
            gi = -pr.copy(); gi[c] += 1
            np.add.at(g[nf:], ids, -gi)
    reg = 0.01 * (theta ** 2).sum()
    return tot + reg, g + 0.02 * theta

def fit(sym, order, feats=FEATS, use_int=True):
    idx = [FEATS.index(f) for f in feats]
    ev = [(X[:, idx], c, ids) for X, c, ids in events(sym, order)]
    nf = len(idx); th0 = np.zeros(nf + (len(SYMS) if use_int else 0))
    r = minimize(nll, th0, args=(ev, nf, use_int), jac=True, method='L-BFGS-B')
    base = sum(np.log(len(ids)) for X, c, ids in ev)
    return dict(ll=-float(r.fun), ll_uniform=-float(base), coef=dict(zip(feats, [round(float(x), 3) for x in r.x[:nf]])), n=len(ev))

def rows_order(rows): return [r * 17 + c for r in rows for c in range(17)]
ORDERS = {
    'cipher rows (L→R, top→bottom)': rows_order(range(20)),
    'cipher rows reversed (bottom→top, R→L)': rows_order(range(20))[::-1],
    'plaintext order (knight path)': PTO,
    'plaintext order reversed': PTO[::-1],
    'cipher columns': [r * 17 + c for c in range(17) for r in range(20)],
    'rows 10–20 then 1–9': rows_order(list(range(9, 20)) + list(range(0, 9))),
    'top/bottom interleave': rows_order([x for pair in zip(range(10), range(19, 9, -1)) for x in pair]),
    'triangle grid rows (row r from col 2r)': [r * 17 + (c + 2 * (r % 9)) % 17 for r in range(18) for c in range(17)] + rows_order([18, 19]),
}
if __name__ == '__main__':
    res = {}
    for name, o in ORDERS.items():
        assert sorted(o) == list(range(340))
        f = fit(list(z.C), o)
        f0 = fit(list(z.C), o, feats=['same_row', 'row_above', 'row_below'])
        res[name] = dict(full=f, rows_only=f0)
        print(f"{name:42s} LL={f['ll']:.1f} (uniform {f['ll_uniform']:.1f}) coef={f['coef']} | rows-only LL={f0['ll']:.1f} {f0['coef']}", flush=True)
    json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'choice_model.json'), 'w'), indent=1)
