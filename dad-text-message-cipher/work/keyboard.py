"""Keyboard-mash test: QWERTY geometry of consecutive letters (adjacent keys, same key,
mean key distance, same-hand runs) for the ciphertext vs uniform random letters,
vs the English controls, and vs Vigenere-encrypted controls (Monte Carlo)."""
import random, statistics
import numpy as np
import lm, periodic
rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
off = [0.0, 0.25, 0.75]
pos = {c: (x + off[r], r) for r, row in enumerate(rows) for x, c in enumerate(row)}
left = set("QWERTASDFGZXCVB")
def feats(s):
    d = [np.hypot(pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]) for a, b in zip(s, s[1:])]
    adj = sum(0 < x <= 1.3 for x in d) / len(d)
    same = sum(a == b for a, b in zip(s, s[1:])) / len(d)
    alt = sum((a in left) != (b in left) for a, b in zip(s, s[1:])) / len(d)
    return np.mean(d), adj, same, alt
o = feats(lm.CT)
rng = random.Random(2)
R = np.array([feats("".join(rng.choice(lm.A) for _ in range(48))) for _ in range(20000)])
ctrl = [l.strip() for l in open("controls.txt") if l.strip()]
E = np.array([feats(s) for s in ctrl])
V = np.array([feats(periodic.encrypt("vig", s, "".join(rng.choice(lm.A) for _ in range(rng.randrange(4, 12))))) for s in ctrl for _ in range(20)])
names = ["mean key distance", "adjacent-key bigram rate", "same-key rate", "hand alternation"]
with open("../results/keyboard.tsv", "w") as f:
    f.write("feature\tciphertext\trandom_mean\trandom_P_low\trandom_P_high\tenglish_mean\tvigenere_mean\n")
    for i, nm in enumerate(names):
        row = (nm, o[i], R[:, i].mean(), (R[:, i] <= o[i]).mean(), (R[:, i] >= o[i]).mean(), E[:, i].mean(), V[:, i].mean())
        f.write("%s\t%.3f\t%.3f\t%.4f\t%.4f\t%.3f\t%.3f\n" % row)
        print("%-26s ct %.3f | random %.3f (P<= %.4f, P>= %.4f) | English %.3f | Vigenere(English) %.3f" % row)
