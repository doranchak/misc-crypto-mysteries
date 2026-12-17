"""Noise floor: best periodic-attack score on 12 uniformly random 48-letter strings
per period/family, to compare with the ciphertext's best (results/periodic_ct.tsv) and
with the scores of true English controls (results/periodic_controls.tsv)."""
import random, statistics
import lm, periodic
rng = random.Random(99)
rand = ["".join(rng.choice(lm.A) for _ in range(48)) for _ in range(12)]
ctbest = {}
for l in open("../results/periodic_ct.tsv"):
    if l.startswith("family"): continue
    f, p, s, k = l.split("\t"); ctbest[(f, int(p))] = float(s)
with open("../results/noisefloor.tsv", "w") as f:
    f.write("family\tperiod\tnoise_mean\tnoise_max\tct_best\n")
    for fam in ["vig", "beau", "pauto"]:
        for p in [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 20, 24]:
            xs = [periodic.solve(fam, r, p, restarts=10, rng=random.Random(i))[0] for i, r in enumerate(rand)]
            row = (fam, p, statistics.mean(xs), max(xs), ctbest[(fam, p)])
            f.write("%s\t%d\t%.1f\t%.1f\t%.1f\n" % row)
            print("%s\t%d\tnoise mean %.1f max %.1f\tct %.1f" % row, flush=True)
