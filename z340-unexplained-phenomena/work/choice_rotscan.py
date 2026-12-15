"""Scan the starting row of a cyclic row-major writing order; fit the choice model for each.
Calibrate with data generated (row-major from row 1) by the full fitted model incl. its LRU/MRU terms."""
import numpy as np, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
import choice_model as cm
from choice_calib import fit_full, generate
FE = cm.FEATS
def rot(s): return [((r + s) % 20) * 17 + c for r in range(20) for c in range(17)]
def scan(sym):
    return np.array([fit_full(sym, rot(s), FE)[0] for s in range(20)])
real = scan(list(z.C))
print('real LL by start row:', ' '.join(f'{s+1}:{v:.1f}' for s, v in enumerate(real)))
print('best start row', int(real.argmax()) + 1, 'margin over row 1:', round(float(real.max() - real[0]), 2))
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
rng = np.random.default_rng(12)
ll, th = fit_full(list(z.C), rot(0), FE)
beta, alpha = th[:len(FE)], th[len(FE):]
print('generator coefs (row-major from row 1):', dict(zip(FE, np.round(beta, 2))))
margins = []; best = []
for i in range(NS):
    s = generate(rot(0), beta, FE, alpha, rng)
    sc = scan(s)
    margins.append(float(sc.max() - sc[0])); best.append(int(sc.argmax()) + 1)
    # how much does row 10 start beat row 1
margins = np.array(margins)
d10 = None
print('sim: best start row counts', {k: best.count(k) for k in sorted(set(best))})
print('sim: margin(best - row1) mean %.2f q90 %.2f q95 %.2f; real %.2f' % (margins.mean(), np.quantile(margins, .9), np.quantile(margins, .95), real.max() - real[0]))
json.dump(dict(real=real.tolist(), sim_margins=margins.tolist(), sim_best=best), open(os.path.join(z.HERE, '..', 'results', 'choice_rotscan.json'), 'w'))
