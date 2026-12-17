"""Repeat-distance profile: number of positions i with s[i]==s[i+d] for d=1..16,
ciphertext vs uniform random letters (Monte Carlo), with Poisson-style tail p-values."""
import random
import numpy as np
import lm
ct = lm.CT; n = len(ct)
def prof(s):
    return [sum(s[i] == s[i + d] for i in range(len(s) - d)) for d in range(1, 17)]
obs = prof(ct)
rng = random.Random(11)
N = 100000
sims = np.array([prof("".join(rng.choice(lm.A) for _ in range(n))) for _ in range(N)])
shuf = []
L = list(ct)
for _ in range(N):
    rng.shuffle(L); shuf.append(prof("".join(L)))
shuf = np.array(shuf)
with open("../results/repeat_distance.tsv", "w") as f:
    f.write("d\tobserved\trandom_mean\tP_random(>=obs)\tP_shuffle(>=obs)\n")
    for d in range(16):
        row = (d + 1, obs[d], sims[:, d].mean(), (sims[:, d] >= obs[d]).mean(), (shuf[:, d] >= obs[d]).mean())
        f.write("%d\t%d\t%.2f\t%.4f\t%.4f\n" % row)
        print("d=%2d obs %d  random mean %.2f  P(>=obs) random %.4f shuffle %.4f" % row)
# combined short-range (d=1..3) excess
o = sum(obs[:3]); s = sims[:, :3].sum(axis=1); sh = shuf[:, :3].sum(axis=1)
print("d=1..3 total obs %d random mean %.2f P %.4f shuffle P %.4f" % (o, s.mean(), (s >= o).mean(), (sh >= o).mean()))
