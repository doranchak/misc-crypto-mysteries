"""Longer Playfair SA (300k iterations/restart, slower cooling) to test whether 48-letter
Playfair controls can be solved at all.  usage: python3.11 playfair_sa2.py restarts ct tag"""
import sys, random, math
import numpy as np
import lm, playfair
restarts = int(sys.argv[1]); ct = sys.argv[2] if len(sys.argv) > 2 else lm.CT; tag = sys.argv[3] if len(sys.argv) > 3 else "ct"
C = playfair.to25(ct)
rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
def sc(k): return float(playfair.score25(playfair.decrypt_many(C, np.array([k])))[0])
results = []
for rs in range(restarts):
    key = list(range(25)); rng.shuffle(key); cur = sc(key); best = (cur, key[:])
    T0, T1, iters = 10.0, 1.0, 300000
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        k = key[:]; m = rng.random()
        if m < 0.85:
            i, j = rng.sample(range(25), 2); k[i], k[j] = k[j], k[i]
        elif m < 0.92:
            i, j = rng.sample(range(5), 2)
            for c in range(5): k[i*5+c], k[j*5+c] = k[j*5+c], k[i*5+c]
        else:
            i, j = rng.sample(range(5), 2)
            for r in range(5): k[r*5+i], k[r*5+j] = k[r*5+j], k[r*5+i]
        s = sc(k)
        if s >= cur or rng.random() < math.exp((s - cur) / T):
            key, cur = k, s
            if cur > best[0]: best = (cur, key[:])
    results.append(best)
    print("restart %d best %.1f %s" % (rs, best[0], "".join(playfair.A25[x] for x in best[1])), flush=True)
best = max(results)
pt = lm.tos(playfair.MAP26[playfair.decrypt_many(C, np.array([best[1]]))[0]])
open(f"../results/playfair_sa2_{tag}.txt", "w").write("%.1f\t%s\t%s\n" % (best[0], "".join(playfair.A25[x] for x in best[1]), pt))
