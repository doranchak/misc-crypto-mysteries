#!/usr/bin/env python3
"""Side experiment: can the plugboard be found WITHOUT the crib?
Rotor settings as stated; simulated annealing over plugboards, quadgram score of the
decryption (word breaks kept: quadgrams counted inside the space-separated words plus
leading/trailing word-boundary trigrams are ignored for simplicity).
usage: python3 ciphertext_only.py QUADGRAM_FILE [restarts] [iters]"""
import math, os, random, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from solve import A, CIPHERTEXT, SETTINGS, scrambler_sequence, pairs_of

qfile = sys.argv[1]
restarts = int(sys.argv[2]) if len(sys.argv) > 2 else 40
iters = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
counts = {}
for line in open(qfile):
    g, n = line.split()
    counts[g] = int(n)
tot = sum(counts.values())
floor = math.log10(0.01 / tot)
Q = [floor] * (26 ** 4)
for g, n in counts.items():
    Q[((A.index(g[0]) * 26 + A.index(g[1])) * 26 + A.index(g[2])) * 26 + A.index(g[3])] = math.log10(n / tot)

ct = [A.index(x) for x in CIPHERTEXT if x in A]
S = [s for _, s in scrambler_sequence(len(ct), **SETTINGS)]
bounds, k = [], 0
for w in CIPHERTEXT.split():
    bounds.append((k, k + len(w))); k += len(w)
TRUE = "AO BQ CD ES FR GH IP JK LU MN TZ VY WX"


def score(P):
    pt = [P[S[i][P[c]]] for i, c in enumerate(ct)]
    t = 0.0
    for a, b in bounds:
        for i in range(a, b - 3):
            t += Q[((pt[i] * 26 + pt[i + 1]) * 26 + pt[i + 2]) * 26 + pt[i + 3]]
    return t, pt


def move(P, rng):
    P = P[:]
    a, b = rng.sample(range(26), 2)
    pa, pb = P[a], P[b]
    if pa == b:                      # unplug a-b
        P[a], P[b] = a, b
        return P
    # free a and b from their partners, then plug a-b; old partners pair up or stay single
    P[pa], P[pb] = pa, pb
    P[a], P[b] = b, a
    if pa != a and pb != b and rng.random() < 0.5:
        P[pa], P[pb] = pb, pa
    return P


rng = random.Random(42)
best_overall = None
true_P = list(range(26))
for pr in TRUE.split():
    x, y = A.index(pr[0]), A.index(pr[1]); true_P[x], true_P[y] = y, x
print("true plugboard score:", round(score(true_P)[0], 2))
t0 = time.time()
for r in range(restarts):
    P = list(range(26))
    cur, _ = score(P)
    best, bestP = cur, P
    T = 2.0
    for it in range(iters):
        T = 2.0 * (1 - it / iters) + 0.05
        Pn = move(P, rng)
        s, _ = score(Pn)
        if s > cur or rng.random() < math.exp((s - cur) / T):
            P, cur = Pn, s
            if s > best:
                best, bestP = s, Pn
    _, pt = score(bestP)
    right = len(set(pairs_of(bestP).split()) & set(TRUE.split()))
    print(f"restart {r:3d}: score {best:8.2f}  correct pairs {right:2d}/13  "
          f"{'SOLVED' if bestP == true_P else ''}", flush=True)
    if best_overall is None or best > best_overall[0]:
        best_overall = (best, bestP)
print(f"{time.time()-t0:.0f}s; best score {best_overall[0]:.2f}, solved={best_overall[1]==true_P}")
