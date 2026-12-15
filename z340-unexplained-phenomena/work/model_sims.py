"""Generate N ciphers from the fitted choice model (rows written L->R top->bottom; avoidance of homophones already
in the same row / row above; LRU & MRU terms; symbol popularity) and cache them."""
import numpy as np, os, sys, json, time
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
import choice_model as cm
from choice_calib import generate
FE = cm.FEATS
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
order = list(range(340))
ev = cm.events(list(z.C), order)
r = minimize(cm.nll, np.zeros(len(FE) + len(cm.SYMS)), args=(ev, len(FE), True), jac=True, method='L-BFGS-B')
beta, alpha = r.x[:len(FE)], r.x[len(FE):]
rng = np.random.default_rng(31)
t0 = time.time()
out = np.empty((N, 340), dtype=np.int16)
for i in range(N):
    s = generate(order, beta, FE, alpha, rng)
    out[i] = [cm.SID[x] for x in s]
np.save(os.path.join(z.HERE, '..', 'results', 'model_sims.npy'), out)
json.dump(dict(beta=dict(zip(FE, beta.tolist())), n=N), open(os.path.join(z.HERE, '..', 'results', 'model_params.json'), 'w'), indent=1)
print('done', N, round(time.time() - t0, 1), 's', dict(zip(FE, np.round(beta, 2))))
