"""Calibrate the tens/units digit chi-square of Part 3 against simulated SSC encryptions of Spanish text:
(a) decade-row table with units placed at random within each row (like MTC3 Figure 1),
(b) decade-row table with units nearly monotone along each row (like Peinado's Fig. 2, local swaps),
(c) uniformly random 2-digit numbers (e.g. a figure code), for reference.
Usage: python3.11 -I digit_chi2_sim.py CORPUS N CIPHER"""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ssc_sim import sample_pt, ALPHA

def ic(xs):
    c = Counter(xs); n = len(xs)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def chi2(xs):
    c = Counter(xs); e = len(xs) / 10
    return sum((c[str(d)] - e) ** 2 / e for d in range(10))

def table_monotone(rng, ncol=28):
    while True:
        cols = [[] for _ in range(ncol)]
        for d in range(10):
            cand = list(range(ncol)); rng.shuffle(cand); cand.sort(key=lambda c: len(cols[c]))
            pick = sorted(cand[:10])
            us = list(range(10))
            if rng.random() < 0.5: us.reverse()
            for _ in range(3):                      # a few local swaps
                i = rng.randrange(9); us[i], us[i + 1] = us[i + 1], us[i]
            for c, u in zip(pick, us): cols[c].append("%d%d" % (d, u))
        if all(3 <= len(c) <= 5 for c in cols): return cols

def table_random(rng, ncol=28):
    from ssc_sim import make_table
    return make_table(rng, ncol)

rng = random.Random(5)
lines = [l.strip() for l in open(sys.argv[1]) if len(l) > 5000]
N = int(sys.argv[2])
ct = open(sys.argv[3]).read().split()
obs_t, obs_u = chi2([x[0] for x in ct]), chi2([x[1] for x in ct])
print("observed: tens chi2 %.1f  units chi2 %.1f" % (obs_t, obs_u))
for name, mk in [("random-in-row", table_random), ("monotone rows", table_monotone), ("uniform 00-99", None)]:
    ts, us = [], []
    for _ in range(N):
        pt = sample_pt(lines, rng)
        if mk:
            cols = mk(rng); perm = list(range(28)); rng.shuffle(perm)
            key = {l: cols[perm[i]] for i, l in enumerate(ALPHA)}
            c = [rng.choice(key[ch]) for ch in pt]
        else:
            c = ["%02d" % rng.randrange(100) for _ in pt]
        ts.append(chi2([x[0] for x in c])); us.append(chi2([x[1] for x in c]))
    pt_ = sum(t >= obs_t for t in ts) / N; pu_ = sum(u >= obs_u for u in us) / N
    print("%-14s tens mean %.1f  P(>=obs) %.3f | units mean %.1f  P(>=obs) %.3f" % (name, sum(ts) / N, pt_, sum(us) / N, pu_))
