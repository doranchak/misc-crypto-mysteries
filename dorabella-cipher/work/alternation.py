"""Key-invariant vowel/consonant alternation test (max-cut of the bigram graph).
z = (maxcut fraction of text - mean over its shuffles) / sd.  Run for Dorabella,
English plaintexts (any MASC key gives the same value), and shuffles."""
import sys, os, json, random, statistics as st
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from runner import english_controls, merge24

def maxcut(seq, rnd, restarts=12):
    syms = sorted(set(seq)); ix = {s: i for i, s in enumerate(syms)}; k = len(syms)
    A = np.zeros((k, k))
    for a, b in zip(seq, seq[1:]):
        if a != b:
            A[ix[a], ix[b]] += 1; A[ix[b], ix[a]] += 1
    tot = A.sum() / 2; best = 0
    for _ in range(restarts):
        side = np.array([rnd.random() < .5 for _ in range(k)])
        improved = True
        while improved:
            improved = False
            for i in rnd.sample(range(k), k):
                same = A[i, side == side[i]].sum(); diff = A[i, side != side[i]].sum()
                if same > diff:
                    side[i] = not side[i]; improved = True
        cut = A[np.ix_(side, ~side)].sum()
        best = max(best, cut / tot)
    return best

def zscore(seq, rnd, nsh=60):
    v = maxcut(seq, rnd); sh = []
    for _ in range(nsh):
        l = list(seq); rnd.shuffle(l); sh.append(maxcut(l, rnd))
    return v, (v - st.mean(sh)) / st.stdev(sh)

rnd = random.Random(3)
dv, dz = zscore(USER_CODES, rnd, 400)
print(f"Dorabella: maxcut {dv:.3f}  z={dz:.2f}")
ctl = [merge24(p) for p in english_controls(150, seed=9)]
cz = [zscore(list(p), rnd)[1] for p in ctl]
print(f"English 87-letter texts: z mean {st.mean(cz):.2f} sd {st.stdev(cz):.2f}; fraction with z <= Dorabella: {sum(z <= dz for z in cz)/len(cz):.2f}")
D = USER_CODES[:]; sz = []
for i in range(150):
    rnd.shuffle(D); sz.append(zscore(D, rnd)[1])
print(f"Shuffled Dorabella: z mean {st.mean(sz):.2f} sd {st.stdev(sz):.2f}; fraction with z >= Dorabella: {sum(z >= dz for z in sz)/len(sz):.3f}")
json.dump({"dora": [dv, dz], "english_z": cz, "shuffle_z": sz}, open(os.path.join(ROOT, "data", "alternation.json"), "w"))
