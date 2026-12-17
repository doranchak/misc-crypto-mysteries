"""Calibrate Playfair SA as a detector: best SA score (10 restarts) on 8 Playfair-English
controls (random squares, 48 letters) vs 8 random 48-letter strings without doubled
digraphs (I/J merged), vs the ciphertext's own run (results/playfair_sa_ct.log)."""
import random, re, io, contextlib
import numpy as np
import lm, playfair
rng = random.Random(21)
ctrl = [l.strip() for l in open("controls.txt") if l.strip()]
rows = []
def run(ct):
    with contextlib.redirect_stdout(io.StringIO()):
        sc, sq, pt = playfair.sa_attack(ct, "calib_tmp", 10)
    return sc
for i in range(8):
    sq = list(playfair.A25); rng.shuffle(sq)
    kw = "".join(sq)
    pt = ctrl[(i * 5) % len(ctrl)]
    ct = playfair.encrypt(pt + "QQQQ", kw)[:48]
    rows.append(("playfair_english", i, run(ct)))
    print(rows[-1], flush=True)
for i in range(8):
    while True:
        s = "".join(rng.choice(playfair.A25) for _ in range(48))
        if all(s[k] != s[k + 1] for k in range(0, 48, 2)): break
    rows.append(("random", i, run(s)))
    print(rows[-1], flush=True)
import os
os.remove("../results/playfair_sa_calib_tmp.txt")
with open("../results/playfair_calib.tsv", "w") as f:
    f.write("kind\tindex\tbest_SA_score_10_restarts\n")
    for r in rows:
        f.write("%s\t%d\t%.1f\n" % r)
