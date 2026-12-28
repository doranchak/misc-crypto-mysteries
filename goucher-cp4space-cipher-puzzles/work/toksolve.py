"""Generic token -> letter hill-climb (homophonic allowed; one optional 'delete' symbol for spaces/nulls)."""
import random, numpy as np, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Q, A
def solve(tokens, restarts=10, iters=20000, seed=0, allow_null=True):
    rnd = random.Random(seed)
    types = sorted(set(tokens)); ti = {t: i for i, t in enumerate(types)}; seq = np.array([ti[t] for t in tokens])
    freq = np.array([8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,.15,.77,4.0,2.4,6.7,7.5,1.9,.095,6.0,6.3,9.1,2.8,.98,2.4,.15,2.0,.074])
    K = 27 if allow_null else 26
    def score(key):
        v = key[seq]; v = v[v < 26]
        if len(v) < 4: return -1e9
        k = ((v[:-3]*26 + v[1:-2])*26 + v[2:-1])*26 + v[3:]
        return (float(Q[k].sum()) - 6.0*(len(seq)-len(v))) / len(seq)
    best = (-1e18, None)
    for r in range(restarts):
        key = np.array([rnd.choices(range(26), weights=freq)[0] for _ in types]); s = score(key)
        T = 0.02
        for it in range(iters):
            i = rnd.randrange(len(types)); old = key[i]; key[i] = rnd.randrange(K)
            s2 = score(key)
            if s2 >= s or rnd.random() < np.exp((s2-s)/T): s = s2
            else: key[i] = old
            T = max(0.0005, T*0.9997)
        if s > best[0]: best = (s, key.copy())
    key = best[1]
    txt = ''.join(A[k] if k < 26 else '_' for k in key[seq])
    return best[0], {t: (A[key[ti[t]]] if key[ti[t]] < 26 else '_') for t in types}, txt
