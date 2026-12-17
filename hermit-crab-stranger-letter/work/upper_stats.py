"""Statistics of the upper-right triangle (the part OP called random),
compared with the poem triangle and with uniform random filler."""
import os, random, collections
from common import load_grid, num2let, lower_diagonals, upper_cells, RES

g = load_grid()
up = [g[r][c] for r, c in upper_cells() if g[r][c] is not None]
low = [g[r][c] for r, c in lower_diagonals()]


def ic(seq):
    n = len(seq)
    cnt = collections.Counter(seq)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def chi2_uniform(seq, k=26):
    n = len(seq)
    cnt = collections.Counter(seq)
    e = n / k
    return sum((cnt.get(i, 0) - e) ** 2 / e for i in range(1, k + 1))


out = []
cu = collections.Counter(up)
out.append("Upper-right triangle: %d numbers (2 empty cells)" % len(up))
out.append("count of each number 1..26:")
out.append("  " + " ".join("%d:%d" % (i, cu.get(i, 0)) for i in range(1, 27)))
out.append("  as letters: " + " ".join("%s:%d" % (num2let(i), cu.get(i, 0)) for i in sorted(range(1, 27), key=lambda i: num2let(i))))
out.append("IC (x26) upper = %.3f   (English ~1.73, uniform random = 1.00)" % (26 * ic(up)))
out.append("IC (x26) poem triangle = %.3f" % (26 * ic(low)))
out.append("chi2 vs uniform (25 dof) upper = %.1f" % chi2_uniform(up))

# simulate uniform filler
random.seed(1)
sims = [26 * ic([random.randint(1, 26) for _ in range(len(up))]) for _ in range(20000)]
sims.sort()
p = sum(1 for s in sims if s >= 26 * ic(up)) / len(sims)
out.append("uniform 1..26 filler, %d numbers: IC 5%%/50%%/95%% = %.3f / %.3f / %.3f ; P(IC >= observed) = %.3f"
           % (len(up), sims[1000], sims[10000], sims[19000], p))

# English-like text of the same length enciphered with a 10-letter Vigenere would give ~1.2
# Count letters that never occur in the poem triangle vs the upper triangle
poem_letters = set(num2let(v) for v in low[:161])
out.append("letters used by the poem: %s (%d)" % ("".join(sorted(poem_letters)), len(poem_letters)))
rare = "JQXZVK"
out.append("rare letters J,Q,X,Z,V,K in upper triangle: %d of %d (%.0f%%); in English ~2%%"
           % (sum(cu.get(i, 0) for i in range(1, 27) if num2let(i) in rare), len(up),
              100 * sum(cu.get(i, 0) for i in range(1, 27) if num2let(i) in rare) / len(up)))
open(os.path.join(RES, "upper_stats.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
