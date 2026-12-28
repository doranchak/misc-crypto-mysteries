"""Word-coverage scorer: fraction of characters covered by dictionary words (len>=3) in best DP segmentation.
Prints numbers only."""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
W = {}
for line in open(os.path.join(HERE, 'count_1w_top50k.txt')):
    p = line.split()
    if len(p) >= 2: W[p[0]] = int(p[1])
TOT = sum(W.values())
LOGP = {w: math.log10(c / TOT) for w, c in W.items() if len(w) >= 2 or w in ('a', 'i')}
def segment(s, maxlen=20):
    n = len(s); best = [(-1e18, None)] * (n + 1); best[0] = (0.0, None)
    for i in range(1, n + 1):
        for j in range(max(0, i - maxlen), i):
            w = s[j:i]
            lp = LOGP.get(w)
            if lp is None: lp = -10.0 * len(w)  # unknown char penalty
            v = best[j][0] + lp
            if v > best[i][0]: best[i] = (v, j)
    out = []; i = n
    while i > 0:
        j = best[i][1]; out.append(s[j:i]); i = j
    return out[::-1]
def coverage(s):
    seg = segment(s)
    cov = sum(len(w) for w in seg if w in LOGP and len(w) >= 3)
    return cov / max(1, len(s)), seg
