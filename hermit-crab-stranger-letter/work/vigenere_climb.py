"""Unknown-key Vigenere test on the upper-right triangle.
For each reading order and each period 1..20, pick the column shifts that
maximise English quadgram score (coordinate ascent, 3 restarts).  Do the same
for random rearrangements of the same numbers, to see what a no-message grid
scores with the same freedom.
Usage: vigenere_climb.py QUADGRAMS.npy"""
import os, sys, random
import numpy as np
from common import load_grid, RES, A
from orders import orders

LPF = np.load(sys.argv[1]).reshape(-1)
g = load_grid()
PERIODS = range(1, 21)


def climb(base, p, rng):
    """base: array of letter indices (0..25). Returns best mean quadgram score."""
    L = len(base)
    colid = np.arange(L) % p
    best_overall = -99.0
    for restart in range(3):
        key = rng.integers(0, 26, p)
        cur = -99.0
        for rnd in range(4):
            changed = False
            for j in range(p):
                trial = np.repeat(key[None, :], 26, axis=0)
                trial[:, j] = np.arange(26)
                m = (base[None, :] + trial[:, colid]) % 26
                idx = ((m[:, :-3] * 26 + m[:, 1:-2]) * 26 + m[:, 2:-1]) * 26 + m[:, 3:]
                sc = LPF[idx].mean(axis=1)
                k = int(sc.argmax())
                if sc[k] > cur + 1e-9:
                    cur = float(sc[k])
                    if key[j] != k:
                        key[j] = k
                        changed = True
            if not changed:
                break
        best_overall = max(best_overall, cur)
    return best_overall


rng = np.random.default_rng(11)
real = {}
for oname, cells in orders.items():
    base = np.array([(g[r][c] - 1 + 7) % 26 for r, c in cells])
    for p in PERIODS:
        real[(oname, p)] = climb(base, p, rng)

# null: random rearrangements, same orders/periods
random.seed(5)
vals = [g[r][c] for r, c in orders["rows L-R"]]
NNULL = 20
null = {p: [] for p in PERIODS}
for t in range(NNULL):
    for oname in orders:
        vv = vals[:]
        random.shuffle(vv)
        base = np.array([(v - 1 + 7) % 26 for v in vv])
        for p in PERIODS:
            null[p].append(climb(base, p, rng))

out = ["Unknown-key Vigenere, coordinate ascent on quadgram score (higher = more English-like).",
       "Poem triangle scores -10.31 with the plain 1=H key.",
       "Null: %d runs; each run rearranges the numbers at random once per reading order (%d) and keeps"
       % (NNULL, len(orders)),
       "the best of those %d, i.e. the same search as the real grid." % len(orders),
       "period | best real order                            | real best | null best-of-%d: median / max" % len(orders)]
for p in PERIODS:
    o, s = max(((o, real[(o, p)]) for o in orders), key=lambda x: x[1])
    no = len(orders)
    nl = sorted(max(null[p][t * no:(t + 1) * no]) for t in range(NNULL))
    out.append("%6d | %-42s | %9.3f | %7.3f / %7.3f" % (p, o, s, nl[len(nl) // 2], nl[-1]))
open(os.path.join(RES, "vigenere_climb.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
