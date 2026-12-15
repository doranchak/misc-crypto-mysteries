"""SSC simulator: random homophone table with the real-table structure (10 decade rows, each decade's 10 numbers
in 10 distinct columns; every column ends up with 3-5 numbers), random strip (letter->column), random homophone
choice. Used for (1) plausibility statistics of the Part 3 ciphertext and (2) planted controls.
Library + CLI: python3.11 -I ssc_sim.py CORPUS N  -> stats over N simulated 142-letter encryptions."""
import random, sys
from collections import Counter

ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def make_table(rng, ncol=28, lo=3, hi=5, decade_rows=True):
    """returns list of columns, each a list of 2-digit strings"""
    while True:
        cols = [[] for _ in range(ncol)]
        ok = True
        if decade_rows:
            for d in range(10):
                # choose 10 columns, preferring columns with fewer entries so sizes stay in [lo,hi]
                cand = list(range(ncol)); rng.shuffle(cand)
                cand.sort(key=lambda c: len(cols[c]))
                pick = cand[:10]
                us = list(range(10)); rng.shuffle(us)
                for c, u in zip(pick, us):
                    cols[c].append("%d%d" % (d, u))
        else:
            nums = ["%02d" % i for i in range(100)]; rng.shuffle(nums)
            for i, x in enumerate(nums):
                cols[i % ncol].append(x)
        if all(lo <= len(c) <= hi for c in cols):
            return cols

def encrypt(pt, rng, ncol=28, decade_rows=True, letters=ALPHA):
    cols = make_table(rng, ncol, decade_rows=decade_rows)
    perm = list(range(ncol)); rng.shuffle(perm)
    key = {l: cols[perm[i]] for i, l in enumerate(letters)}
    return [rng.choice(key[c]) for c in pt], key

def sample_pt(lines, rng, n=142):
    while True:
        s = rng.choice(lines)
        if len(s) < 5 * n: continue
        i = rng.randrange(len(s) - 3 * n)
        i = s.find(" ", i) + 1
        pt = s[i:].replace(" ", "")[:n]
        if len(pt) == n: return pt

if __name__ == "__main__":
    rng = random.Random(7)
    lines = [l.strip() for l in open(sys.argv[1]) if len(l) > 5000]
    N = int(sys.argv[2])
    st = []
    for _ in range(N):
        pt = sample_pt(lines, rng)
        ct, _ = encrypt(pt, rng)
        c = Counter(ct)
        st.append((len(c), sum(1 for v in c.values() if v == 1), max(c.values())))
    for k, name in enumerate(["distinct", "singletons", "max"]):
        v = sorted(x[k] for x in st)
        print("%-10s mean %.1f  5%% %d  50%% %d  95%% %d" % (name, sum(v) / N, v[N // 20], v[N // 2], v[N * 19 // 20]))
    ct = open(sys.argv[3]).read().split() if len(sys.argv) > 3 else None
    if ct:
        c = Counter(ct); print("observed: distinct %d singletons %d max %d" % (len(c), sum(1 for v in c.values() if v == 1), max(c.values())))
