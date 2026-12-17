"""IC calibration: index of coincidence of 48-letter English chunks (en_corpus from the
tibia-469 folder) and of uniform random letters, vs the ciphertext; plus how often a
48-letter English chunk lacks all of E, N, S, T."""
import random, re, statistics
from collections import Counter
import lm
src = open("../src/en_corpus_tibia469.txt").read()
def ic(s):
    c = Counter(s); n = len(s); return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
r = random.Random(48)
eng = []
while len(eng) < 10000:
    i = r.randrange(len(src) - 200); s = re.sub("[^A-Z]", "", src[i:i + 120])[:48]
    if len(s) == 48: eng.append(s)
rnd = ["".join(r.choice(lm.A) for _ in range(48)) for _ in range(10000)]
x = ic(lm.CT)
lines = ["ciphertext IC %.4f" % x,
         "English 48-letter chunks (N=10000): mean %.4f, P(IC<=ct) = %.4f" % (statistics.mean(map(ic, eng)), sum(ic(s) <= x + 1e-12 for s in eng) / len(eng)),
         "uniform random (N=10000): mean %.4f, P(IC<=ct) = %.4f" % (statistics.mean(map(ic, rnd)), sum(ic(s) <= x + 1e-12 for s in rnd) / len(rnd)),
         "English chunks missing all of E,N,S,T: %d / %d" % (sum(all(c not in s for c in "ENST") for s in eng), len(eng))]
open("../results/ic_calibration.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
