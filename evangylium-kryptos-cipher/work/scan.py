import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ct import CT, KA
from lm import score
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
L = [c for c in CT]
def dec_at(i, kch):  # decrypt CT[i] with key letter kch, rule C = KA[p+k]
    return AZ[(KA.index(CT[i]) - AZ.index(kch)) % 26]
keys = sys.argv[1].split(',')
W = int(sys.argv[2]) if len(sys.argv) > 2 else 10
letters = [i for i, c in enumerate(CT) if c.isalpha()]
best = {}
for key in keys:
    for ph in range(len(key)):
        # phase: key index for letter-position n is (n + ph) % len
        for s in range(0, len(letters) - W + 1):
            pos = letters[s:s + W]
            t = "".join(dec_at(i, key[(n + ph) % len(key)]) for n, i in zip(range(s, s + W), pos))
            sc = score(t)
            if sc > -5.0:
                best.setdefault((key, ph), []).append((s, round(sc, 2)))
for (key, ph), v in best.items():
    # merge runs
    runs = []; 
    for s, sc in v:
        if runs and s <= runs[-1][1] + 1: runs[-1][1] = s
        else: runs.append([s, s])
    runs = [(a, b + W) for a, b in runs if b - a >= 4]
    if runs: print(key, ph, runs)
