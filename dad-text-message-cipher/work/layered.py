"""Two-layer test: undo a simple transposition (reverse, column reads of every
rectangle, rail fence 2-8, each also reversed), then attack the result as periodic
Vigenere / Beaufort / Variant Beaufort / Porta / plaintext-autokey (periods 1-8, coordinate
ascent) and with every dictionary key.  Prints scores/keys only.
usage: python3.11 layered.py -> results/layered_ct.tsv"""
import sys, random
import numpy as np
import lm, periodic

ct = sys.argv[1] if len(sys.argv) > 1 else lm.CT
tag = sys.argv[2] if len(sys.argv) > 2 else "ct"
n = len(ct)


def rail_decode(s, r):
    if r < 2:
        return s
    pat = []
    row, d = 0, 1
    for i in range(len(s)):
        pat.append(row)
        if row == 0: d = 1
        elif row == r - 1: d = -1
        row += d
    order = sorted(range(len(s)), key=lambda i: (pat[i], i))
    out = [None] * len(s)
    for k, i in enumerate(order):
        out[i] = s[k]
    return "".join(out)


variants = {"identity": ct}
for w in [2, 3, 4, 6, 8, 12, 16, 24]:
    h = n // w
    # text written in rows of width w, read off by columns (decode: inverse)
    cols = "".join(ct[r * w + c] for c in range(w) for r in range(h))
    variants[f"read_cols_w{w}"] = cols
    # inverse direction: text was written in columns of height h
    inv = [None] * n
    k = 0
    for c in range(w):
        for r in range(h):
            inv[r * w + c] = ct[k]; k += 1
    variants[f"unwrite_cols_w{w}"] = "".join(inv)
for r in range(2, 9):
    variants[f"rail_decode_{r}"] = rail_decode(ct, r)
for k in list(variants):
    variants[k + "_rev"] = variants[k][::-1]

keys = sorted(set(l.strip().upper() for l in open("/usr/share/dict/words") if l.strip().isalpha() and len(l.strip()) <= 20))
rows = []
for name, v in variants.items():
    C = lm.toi(v)
    best = (0,)
    for fam in ["vig", "beau", "varb", "porta", "pauto"]:
        for p in range(1, 9):
            sc, k, pt = periodic.solve(fam, v, p, restarts=8, rng=random.Random(p))
            if sc > best[0]:
                best = (sc, fam, p, k)
    bestd = (0,)
    for fam in ["vig", "beau", "varb", "pauto"]:
        bylen = {}
        for k in keys:
            bylen.setdefault(len(k), []).append(k)
        for L, ks in bylen.items():
            K = np.array([[ord(c) - 65 for c in k] for k in ks], dtype=np.int64)
            sc = lm.score_batch(periodic.decrypt_many(fam, C, K))
            j = int(np.argmax(sc))
            if sc[j] > bestd[0]:
                bestd = (float(sc[j]), fam, ks[j])
    rows.append((name, best, bestd))
    print(name, "periodic best %.1f %s p%d %s" % best, "| dict best %.1f %s %s" % bestd, flush=True)
with open(f"../results/layered_{tag}.tsv", "w") as f:
    f.write("variant\tperiodic_best\tfamily\tperiod\tkey\tdict_best\tfamily\tkey\n")
    for name, b, d in rows:
        f.write("%s\t%.1f\t%s\t%d\t%s\t%.1f\t%s\t%s\n" % ((name,) + b + d))
