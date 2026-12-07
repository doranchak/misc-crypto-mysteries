"""Posterior source map for the last 18 under the copy models (forward-backward, grid-averaged),
and the English likelihood as a function of the slip rate."""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
import bayes as B
def fb(sym, column, rho, pi, start=N_BODY):
    n = len(sym); obs = [B.SI[s] for s in sym]
    allowed = []
    for t in range(n):
        m = ((np.arange(N_BODY) % 17) == ((start + t) % 17)) if column else np.ones(N_BODY, bool)
        allowed.append(m / m.sum())
    em = [(1 - B.DELTA) * (B.BODY_I == obs[t]) + B.DELTA / B.NSY for t in range(n)]
    A = []; Rr = []; Z = []
    a = pi * allowed[0] * em[0]; r = (1 - pi) * B.FREQ[obs[0]]
    for t in range(n):
        if t:
            newseg = A[-1].sum() * (1 - rho) + Rr[-1]
            cont = np.zeros(N_BODY); cont[1:] = A[-1][:-1] * rho
            a = (cont + newseg * pi * allowed[t]) * em[t]; r = newseg * (1 - pi) * B.FREQ[obs[t]]
        z = a.sum() + r; A.append(a / z); Rr.append(r / z); Z.append(z)
    # backward
    b = np.ones(N_BODY); br = 1.0; post = [None] * n
    for t in range(n - 1, -1, -1):
        g = A[t] * b; gr = Rr[t] * br; s = g.sum() + gr
        post[t] = (g / s, gr / s)
        if t:
            # beta_{t-1}(j) = rho*em_t(j+1)*b(j+1)/Z_t + (1-rho)*NS ; beta_{t-1}(R) = NS
            ns = (pi * (allowed[t] * em[t] * b).sum() + (1 - pi) * B.FREQ[obs[t]] * br) / Z[t]
            bn = np.zeros(N_BODY); bn[:-1] = rho * em[t][1:] * b[1:] / Z[t]
            b = bn + (1 - rho) * ns; br = ns
    return post, sum(math.log10(z) for z in Z)
out = {}
for column in (False, True):
    acc = None; tot = 0.0; lls = []
    for rho in B.RHOS:
        for pi in B.PIS:
            post, ll = fb(LAST, column, rho, pi); lls.append((ll, post))
    m = max(l for l, _ in lls)
    w = [10 ** (l - m) for l, _ in lls]; sw = sum(w)
    pos = []
    for t in range(18):
        pj = sum(wi * p[t][0] for wi, (_, p) in zip(w, lls)) / sw
        pr = sum(wi * p[t][1] for wi, (_, p) in zip(w, lls)) / sw
        top = np.argsort(-pj)[:4]
        pos.append({'t': t, 'sym': LAST[t], 'letter': LASTP[t], 'p_random': float(pr),
                    'sources': [{'pos': int(j) + 1, 'row': int(j) // 17 + 1, 'col': int(j) % 17 + 1, 'p': float(pj[j]), 'pt': BODY_P[j]} for j in top if pj[j] > 0.02]})
    out['column' if column else 'free'] = pos
    print('column' if column else 'free')
    for p in pos:
        print(f"{p['t']+391} {p['sym']} {p['letter']} P(random)={p['p_random']:.2f}  " + '  '.join(f"r{s['row']}c{s['col']}:{s['p']:.2f}" for s in p['sources']))
ctx = BODY_P[-20:]
out['eps_curve'] = [(eps, B.ll_english(LAST, ctx, eps)) for eps in (1e-9, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5)]
out['ll_random'] = B.ll_random(LAST); out['ll_copy_free'] = B.ll_copy(LAST, column=False); out['ll_copy_col'] = B.ll_copy(LAST, column=True)
print('eps curve', [(e, round(l, 2)) for e, l in out['eps_curve']])
json.dump(out, open(os.path.join(HERE, 'results', 'copymap.json'), 'w'))
