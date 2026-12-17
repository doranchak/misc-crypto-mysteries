"""Is the upper-right triangle a message or balanced filler?
1. How flat are the counts?  Compare with uniform random filler and with
   'the numbers 1..26 written round and round' (cycled to 120 cells).
2. Is there a hidden path?  For every cell offset (dr, dc) count how often the
   cell at that offset holds value+1 (or value-1, or the same value), and
   compare with random rearrangements of the same numbers over the same cells.
3. Periodic IC (Vigenere period test) in row and diagonal order."""
import os, random, collections
from math import comb
from common import load_grid, upper_cells, RES, NR, NC

g = load_grid()
cells = [(r, c) for r, c in upper_cells() if g[r][c] is not None]
vals = [g[r][c] for r, c in cells]
cnt = collections.Counter(vals)
out = []

# ---- 1. flatness ----
n = len(vals)
e = n / 26
chi = sum((cnt.get(i, 0) - e) ** 2 / e for i in range(1, 27))
random.seed(3)
sims = []
hits = 0
N = 200000
for _ in range(N):
    c2 = collections.Counter(random.randint(1, 26) for _ in range(n))
    x = sum((c2.get(i, 0) - e) ** 2 / e for i in range(1, 27))
    sims.append(x)
    if x <= chi:
        hits += 1
sims.sort()
out.append("1. Flatness of the %d numbers in the upper-right triangle" % n)
out.append("   counts: " + " ".join("%d:%d" % (i, cnt.get(i, 0)) for i in range(1, 27)))
out.append("   chi-square vs uniform = %.2f (25 degrees of freedom)" % chi)
out.append("   uniform random filler (%d simulations): median chi-square %.1f, 1st percentile %.1f, "
           "min %.1f; simulations as flat as observed: %d" % (N, sims[N // 2], sims[N // 100], sims[0], hits))
cyc = collections.Counter((k % 26) + 1 for k in range(120))
out.append("   1..26 cycled over 120 cells would give: " + " ".join("%d:%d" % (i, cyc[i]) for i in range(1, 27)))
diff = {i: cnt.get(i, 0) - cyc[i] for i in range(1, 27) if cnt.get(i, 0) != cyc[i]}
out.append("   observed minus cycled: %s" % diff)
out.append("   -> differences are exactly: 10 and 16 one short (there are two empty cells),")
out.append("      23 one short and 25 one over (cell r6c11 reads 25 but looks written over a 3).")

# ---- 2. hidden path / fixed offsets ----
pos = {(r, c): g[r][c] for r, c in cells}


def offset_counts(p):
    res = {}
    for dr in range(-4, 5):
        for dc in range(-4, 5):
            if dr == 0 and dc == 0:
                continue
            up = same = down = tot = 0
            for (r, c), v in p.items():
                w = p.get((r + dr, c + dc))
                if w is None:
                    continue
                tot += 1
                d = (w - v) % 26
                up += d == 1
                down += d == 25
                same += d == 0
            res[(dr, dc)] = (up, down, same, tot)
    return res


real = offset_counts(pos)
best_real = max(max(u, d, s) for u, d, s, t in real.values())
null_best = []
for t in range(300):
    vv = vals[:]
    random.shuffle(vv)
    p = dict(zip(cells, vv))
    oc = offset_counts(p)
    null_best.append(max(max(u, d, s) for u, d, s, tt in oc.values()))
null_best.sort()
out.append("")
out.append("2. Fixed-offset path test (offsets dr,dc in -4..4): for each offset, count cells whose")
out.append("   neighbour at that offset holds value+1, value-1 or the same value.")
top = sorted(((max(u, d, s), k, u, d, s, tt) for k, (u, d, s, tt) in real.items()), reverse=True)[:6]
for m, k, u, d, s, tt in top:
    out.append("   offset %-8s +1:%2d  -1:%2d  same:%2d  (of %d pairs; ~%.1f expected each)"
               % (k, u, d, s, tt, tt / 26))
out.append("   best real count %d; random rearrangements (300): median best %d, 95th pct %d, max %d"
           % (best_real, null_best[150], null_best[284], null_best[-1]))

# 8-neighbour consecutive pairs
adj = 0
for (r, c), v in pos.items():
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if (dr or dc) and pos.get((r + dr, c + dc)) == (v % 26) + 1:
                adj += 1
nulladj = []
for t in range(2000):
    vv = vals[:]
    random.shuffle(vv)
    p = dict(zip(cells, vv))
    a = 0
    for (r, c), v in p.items():
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if (dr or dc) and p.get((r + dr, c + dc)) == (v % 26) + 1:
                    a += 1
    nulladj.append(a)
nulladj.sort()
out.append("   cells with an 8-neighbour holding value+1: %d (random: median %d, 5-95%% %d-%d)"
           % (adj, nulladj[1000], nulladj[100], nulladj[1900]))

# ---- 3. periodic IC ----
U = set(cells)
three = {
    "rows L-R": [(r, c) for r in range(NR) for c in range(NC) if (r, c) in U],
    "columns T-B": [(r, c) for c in range(NC) for r in range(NR) if (r, c) in U],
    "diagonals from main outward, each down": [(r, r + k) for k in range(1, NC) for r in range(NR)
                                               if (r, r + k) in U],
}
out.append("")
out.append("3. Mean column IC (x26) for periods 1..20 (English column ~1.7, random ~1.0):")
for oname, order in three.items():
    seq = [g[r][c] for r, c in order]
    line = []
    for p in range(1, 21):
        ics = []
        for j in range(p):
            col = seq[j::p]
            m = len(col)
            cc = collections.Counter(col)
            if m > 1:
                ics.append(26 * sum(v * (v - 1) for v in cc.values()) / (m * (m - 1)))
        line.append("%d:%.2f" % (p, sum(ics) / len(ics)))
    out.append("   %-40s %s" % (oname, " ".join(line)))

open(os.path.join(RES, "upper_structure.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))

# null for the periodic-IC table: best value over the same 60 (order, period) tests
def table_max(valmap):
    best = 0
    for oname, order in three.items():
        seq = [valmap[x] for x in order]
        for p in range(1, 21):
            ics = []
            for j in range(p):
                col = seq[j::p]
                m = len(col)
                cc = collections.Counter(col)
                if m > 1:
                    ics.append(26 * sum(v * (v - 1) for v in cc.values()) / (m * (m - 1)))
            best = max(best, sum(ics) / len(ics))
    return best


real_max = table_max(pos)
nm = []
for t in range(2000):
    vv = vals[:]
    random.shuffle(vv)
    nm.append(table_max(dict(zip(cells, vv))))
nm.sort()
extra = ("   highest value in the table: %.2f; same table for 2000 random rearrangements: "
         "median max %.2f, 95th pct %.2f; rearrangements reaching %.2f: %d of 2000"
         % (real_max, nm[1000], nm[1900], real_max, sum(1 for x in nm if x >= real_max)))
out.append(extra)
open(os.path.join(RES, "upper_structure.txt"), "w").write("\n".join(out) + "\n")
print(extra)
