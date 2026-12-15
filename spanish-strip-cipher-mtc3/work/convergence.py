"""Convergence diagnostic for a solver output file (RANK/PLAIN/KEY blocks): mean pairwise agreement of the
plaintexts of the top-K restarts (fraction of positions with the same letter), and how many of the top K agree
with the best one on >= 90% of positions. Solved controls converge (many restarts reach the same key); junk
optima do not. Prints numbers only. Usage: python3.11 -I convergence.py FILE [K]"""
import sys
fn = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 10
L = open(fn).read().split("\n")
pts, scores = [], []
for i, l in enumerate(L):
    if l.startswith("RANK"):
        p = l.split(); scores.append(float(p[3])); pts.append(L[i + 1][6:])
pts = pts[:K]
def agree(a, b): return sum(x == y for x, y in zip(a, b)) / max(len(a), 1)
pairs = [agree(pts[i], pts[j]) for i in range(len(pts)) for j in range(i + 1, len(pts))]
near = sum(agree(pts[0], p) >= 0.9 for p in pts[1:])
print("top%d: best score %.4f  mean pairwise agreement %.3f  restarts within 90%% of best: %d/%d"
      % (K, scores[0], sum(pairs) / len(pairs), near, len(pts) - 1))
