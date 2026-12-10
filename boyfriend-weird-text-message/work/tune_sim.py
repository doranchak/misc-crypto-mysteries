"""Random search for simulator parameters whose average profile is close to the
real message (9 statistics, each scaled by its simulator spread). Prints the best
parameter sets; the chosen one is pasted into SIM in analyze.py by hand."""
import random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as A

obs = A.text_profile(A.MESSAGE)[0]
KEYS = ["mean_dist", "double_rate", "near_rate", "alternation", "centrality",
        "digit_share", "symbol_share", "upper_share", "word_char_share", "space_share"]

def score(prm, n=150):
    prof = [A.text_profile(A.simulate(random.Random(50000 + i), prm))[0] for i in range(n)]
    tot = 0.0; detail = {}
    for k in KEYS:
        vals = [p[k] for p in prof]
        m = sum(vals) / n; sd = (sum((v - m) ** 2 for v in vals) / n) ** .5 or 1e-3
        z = (obs[k] - m) / sd
        detail[k] = round(z, 2); tot += z * z
    return tot, detail

rng = random.Random(1)
best = []
space = dict(p_jump=(0.03, 0.3), sx=(0.5, 2.0), sy=(0.3, 1.0), p_long=(0.1, 0.5),
             p_caps_lock=(0.1, 0.9), jx=(3.5, 6.0), jy=(0.6, 2.2), jsx=(1.0, 3.0),
             jsy=(0.4, 1.4), strip=(0.15, 1.0), page_w=(0.6, 1.4))
for it in range(int(sys.argv[1]) if len(sys.argv) > 1 else 300):
    prm = dict(A.SIM)
    if best and rng.random() < 0.6:
        base = best[0][1]
        for k, (lo, hi) in space.items():
            prm[k] = min(hi, max(lo, base[k] + rng.gauss(0, (hi - lo) * 0.08)))
    else:
        for k, (lo, hi) in space.items():
            prm[k] = rng.uniform(lo, hi)
    sc, det = score(prm)
    best.append((sc, prm, det)); best.sort(key=lambda t: t[0]); best = best[:5]
for sc, prm, det in best[:3]:
    print(round(sc, 2), {k: round(v, 3) for k, v in prm.items()}, det)
