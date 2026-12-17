"""Column anagramming (u/GIRASOL-GRU's hint): put the 70 characters into an R x W grid
(filled down columns, or across rows), then find the column order whose rows read as English.
Pairwise column-adjacency scores (English bigram log-probs summed over rows) + exact
Held-Karp DP for the best Hamiltonian path, then the top paths are re-scored with quadgrams.
Prints scores and keys; the decrypt is printed only for the overall best order."""
import sys, os, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score, LP
lp4 = LP["en"].astype(np.float64)
p4 = np.exp(lp4); p2 = p4.sum(axis=(2, 3)); p2 /= p2.sum(); l2 = np.log(p2)
def bigram(a, b):
    if not (a.isalpha() and b.isalpha()): return np.mean(l2)
    return l2[ord(a)-65, ord(b)-65]
def grid_cols(text, R, W, fill):
    if fill == "cols":
        return [text[c*R:(c+1)*R] for c in range(W)]
    rows = [text[r*W:(r+1)*W] for r in range(R)]
    return ["".join(rows[r][c] for r in range(R)) for c in range(W)]
def best_paths(cols, k=200):
    W = len(cols); R = len(cols[0])
    S = np.array([[sum(bigram(cols[i][r], cols[j][r]) for r in range(R)) if i != j else -1e9 for j in range(W)] for i in range(W)])
    if W > 15: return []
    # Held-Karp keeping best value per (mask, last)
    INF = -1e18
    dp = np.full((1 << W, W), INF); par = np.full((1 << W, W), -1, dtype=np.int64)
    for i in range(W): dp[1 << i, i] = 0
    for mask in range(1 << W):
        row = dp[mask]
        for last in range(W):
            v = row[last]
            if v == INF: continue
            for nxt in range(W):
                if mask >> nxt & 1: continue
                nm = mask | (1 << nxt); nv = v + S[last, nxt]
                if nv > dp[nm, nxt]: dp[nm, nxt] = nv; par[nm, nxt] = last
    full = (1 << W) - 1; out = []
    for last in range(W):
        path = []; mask = full; cur = last
        while cur != -1:
            path.append(cur); p = par[mask, cur]; mask ^= (1 << cur); cur = p
        out.append((dp[full, last], path[::-1]))
    return sorted(out, reverse=True)
res = []
for text, tag in ((CT, "70"),):
    n = len(text)
    for R in range(2, n):
        if n % R: continue
        W = n // R
        if W < 3 or W > 15: continue
        for fill in ("cols", "rows"):
            cols = grid_cols(text, R, W, fill)
            for bscore, path in best_paths(cols):
                pt = "".join(cols[c][r] for r in range(R) for c in path)
                res.append((score(pt), tag, R, W, fill, [int(x) for x in path], round(bscore / (R*(W-1)), 3)))
res.sort(key=lambda x: -x[0])
for x in res[:15]: print(f"{x[0]:.3f} R={x[2]} W={x[3]} fill={x[4]} order={x[5]} bigram={x[6]}")
b = res[0]
cols = grid_cols(CT, b[2], b[3], b[4])
print("BEST", "".join(cols[c][r] for r in range(b[2]) for c in b[5]))
