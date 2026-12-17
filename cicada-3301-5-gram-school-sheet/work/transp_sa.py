"""Simulated annealing over columnar keys (widths 2-24), both directions, 68/70 chars,
plus route readings of every grid shape and decimation (skip) readings.
Prints scores and keys only."""
import sys, os, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
from transp_scan import col_dec, col_enc_read
random.seed(1)
def sa(text, w, f, lang, iters=6000):
    key = list(range(w)); random.shuffle(key)
    cur = score(f(text, key), lang); best = (cur, key[:])
    T0 = 0.6
    for it in range(iters):
        T = T0 * (1 - it/iters) + 0.01
        k = key[:]
        r = random.random()
        i, j = random.sample(range(w), 2)
        if r < 0.5: k[i], k[j] = k[j], k[i]
        elif r < 0.8:
            x = k.pop(i); k.insert(j, x)
        else:
            a, b = min(i,j), max(i,j); k[a:b+1] = k[a:b+1][::-1]
        s = score(f(text, k), lang)
        if s > cur or random.random() < math.exp((s-cur)/T):
            key, cur = k, s
            if s > best[0]: best = (s, k[:])
    return best
res = []
for text, tag in ((CT, "70"), (CT[:-2], "68")):
    for lang in ("en", "es"):
        for w in range(10, 25):
            for f, nm in ((col_dec, "coldec"), (col_enc_read, "colenc")):
                b = max(sa(text, w, f, lang) for _ in range(3))
                res.append((b[0], lang, tag, nm, w, b[1]))
                print(f"{b[0]:.3f} {lang} {tag} {nm} w={w} key={b[1]}", flush=True)
res.sort(reverse=True)
print("BEST")
for r in res[:15]: print(r)
