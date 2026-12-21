import sys, random, math, numpy as np
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else '.')
from common import Q
def solve(seq, iters=20000, restarts=20, seed=1):
    syms = sorted(set(seq)); idx = {s: i for i, s in enumerate(syms)}
    a = np.array([idx[s] for s in seq])
    rng = random.Random(seed)
    best = (-1e9, None)
    for r in range(restarts):
        key = list(range(26)); rng.shuffle(key); key = key[:len(syms)] if len(syms) <= 26 else None
        key = [rng.randrange(26) for _ in syms]
        def score(k):
            p = np.array(k)[a]
            return float(Q[p[:-3], p[1:-2], p[2:-1], p[3:]].sum())
        cur = score(key); T = 10.0
        for it in range(iters):
            i = rng.randrange(len(syms)); old = key[i]; key[i] = rng.randrange(26)
            s = score(key)
            if s >= cur or rng.random() < math.exp((s - cur) / T): cur = s
            else: key[i] = old
            T = max(0.2, T * 0.9997)
        if cur > best[0]: best = (cur, list(key))
    k = best[1]
    return best[0] / (len(seq) - 3), ''.join(chr(65 + k[idx[s]]) for s in seq), {s: chr(65 + k[idx[s]]) for s in syms}
