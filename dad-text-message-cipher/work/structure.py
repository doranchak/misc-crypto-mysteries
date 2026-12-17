"""Structural statistics of the ciphertext with simulated nulls:
 - 'abba' palindromic 4-grams (JZZJ, XWWX), and how many are pair-aligned
 - reversed adjacent digraphs (Playfair-like signature)
 - doubled letters, repeats, period-16 column coincidences
 - QWERTY keyboard features (row/hand distribution, hand alternation)."""
import random
import numpy as np
import lm
ct = lm.CT
n = len(ct)


def feats(s):
    abba = [i for i in range(len(s) - 3) if s[i] == s[i + 3] and s[i + 1] == s[i + 2] and s[i] != s[i + 1]]
    aligned = [i for i in abba if i % 2 == 0]
    dbl = sum(s[i] == s[i + 1] for i in range(len(s) - 1))
    col16 = sum(s[i] == s[j] for i in range(len(s)) for j in range(i + 16, len(s), 16))
    return len(abba), len(aligned), dbl, col16


f = feats(ct)
print("ciphertext: abba=%d pair-aligned=%d doubles=%d period16-coincidences=%d" % f)
rng = random.Random(5)
N = 200000
ge_abba = ge_al = ge_c16 = 0
for _ in range(N):
    s = "".join(rng.choice(lm.A) for _ in range(n))
    a, al, d, c = feats(s)
    ge_abba += a >= f[0]; ge_al += al >= f[1]; ge_c16 += c >= f[3]
print("uniform random (N=%d): P(abba>=%d)=%.5f  P(pair-aligned abba>=%d)=%.5f  P(col16>=%d)=%.3f" % (
    N, f[0], ge_abba / N, f[1], ge_al / N, f[3], ge_c16 / N))
# shuffles of the ciphertext letters (same letter counts)
ge_abba = ge_al = 0
L = list(ct)
for _ in range(N):
    rng.shuffle(L); a, al, d, c = feats("".join(L))
    ge_abba += a >= f[0]; ge_al += al >= f[1]
print("shuffled ciphertext: P(abba>=%d)=%.5f  P(pair-aligned>=%d)=%.5f" % (f[0], ge_abba / N, f[1], ge_al / N))

# keyboard
rows = {"top": "QWERTYUIOP", "home": "ASDFGHJKL", "bottom": "ZXCVBNM"}
left = set("QWERTASDFGZXCVB")
rc = {k: sum(c in v for c in ct) for k, v in rows.items()}
exp = {k: n * len(v) / 26 for k, v in rows.items()}
alt = sum((ct[i] in left) != (ct[i + 1] in left) for i in range(n - 1)) / (n - 1)
lh = sum(c in left for c in ct)
print("keyboard rows observed", rc, "uniform expectation", {k: round(v, 1) for k, v in exp.items()})
print("left-hand letters %d/%d (uniform exp %.1f); hand alternation %.2f (uniform ~%.2f)" % (
    lh, n, n * 15 / 26, alt, 2 * (15 / 26) * (11 / 26)))
