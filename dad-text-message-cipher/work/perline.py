"""Each 16-letter line under its own affine/Caesar/Atbash key (all 12*26 affine maps,
Atbash = u=25,v=25): top 30 per line by 5-gram score, every combination rescored as a whole.
Also T9 phone-key class reading (letter -> keypad digit) checked for an English
segmentation using the Wiktionary frequency list.  Prints scores only."""
import itertools, math, re
import numpy as np
import lm
C = lm.toi(lm.CT)
lines = [C[i:i + 16] for i in (0, 16, 32)]
maps = [(u, v) for u in [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25] for v in range(26)]
tops = []
for ln in lines:
    P = np.array([(u * ln + v) % 26 for u, v in maps])
    sc = lm.score_batch(P)
    tops.append([(maps[j], P[j]) for j in np.argsort(-sc)[:30]])
best = []
for a, b, c in itertools.product(*tops):
    s = lm.score(lm.tos(np.concatenate([a[1], b[1], c[1]])))
    best.append((s, a[0], b[0], c[0]))
best.sort(reverse=True)
with open("../results/perline_ct.tsv", "w") as f:
    f.write("score\tline1(u,v)\tline2(u,v)\tline3(u,v)\n")
    for r in best[:30]:
        f.write("%.1f\t%s\t%s\t%s\n" % r)
print("per-line affine best:", ["%.1f" % r[0] for r in best[:5]])

# T9
T9 = {c: d for d, s in {"2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL", "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ"}.items() for c in s}
digits = "".join(T9[c] for c in lm.CT)
words = {}
rank = 0
for l in open("../src/wiki-100k_wiktionary_freq.txt", errors="ignore"):
    if l.startswith("#"): continue
    w = re.sub("[^A-Z]", "", l.upper())
    if not w or (len(w) == 1 and w not in "AI"): continue
    rank += 1
    if rank > 30000: break
    d = "".join(T9[c] for c in w)
    lp = -math.log(rank + 10)
    if d not in words or words[d][0] < lp:
        words[d] = (lp, w)
n = len(digits)
dp = [(-1e18, None)] * (n + 1); dp[0] = (0.0, None)
for i in range(n):
    if dp[i][0] < -1e17: continue
    for j in range(i + 1, min(n, i + 15) + 1):
        if digits[i:j] in words:
            lp, w = words[digits[i:j]]
            s = dp[i][0] + lp - 3.0
            if s > dp[j][0]: dp[j] = (s, (i, w))
print("T9 digits:", digits)
if dp[n][0] < -1e17:
    print("T9: no segmentation of the whole string into the 30k most frequent words")
else:
    seg = []; j = n
    while j > 0:
        i, w = dp[j][1]; seg.append(w); j = i
    print("T9 best segmentation score %.1f, %d words, mean word rank-logp %.2f" % (dp[n][0], len(seg), dp[n][0] / len(seg)))
    open("../results/t9_segmentation.txt", "w").write(" ".join(reversed(seg)) + "\n")
