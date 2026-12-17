"""Calibrate the T9 segmentation score: real English controls vs uniform random letters."""
import math, re, random, statistics
import lm
T9 = {c: d for d, s in {"2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL", "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ"}.items() for c in s}
words = {}; rank = 0
for l in open("../src/wiki-100k_wiktionary_freq.txt", errors="ignore"):
    if l.startswith("#"): continue
    w = re.sub("[^A-Z]", "", l.upper())
    if not w or (len(w) == 1 and w not in "AI"): continue
    rank += 1
    if rank > 30000: break
    d = "".join(T9[c] for c in w); lp = -math.log(rank + 10)
    if d not in words or words[d][0] < lp: words[d] = (lp, w)
def seg(s):
    digits = "".join(T9[c] for c in s); n = len(digits)
    dp = [-1e18] * (n + 1); dp[0] = 0
    for i in range(n):
        if dp[i] < -1e17: continue
        for j in range(i + 1, min(n, i + 15) + 1):
            if digits[i:j] in words:
                dp[j] = max(dp[j], dp[i] + words[digits[i:j]][0] - 3.0)
    return dp[n]
ctrl = [l.strip() for l in open("controls.txt") if l.strip()]
rng = random.Random(4)
rnd = ["".join(rng.choice(lm.A) for _ in range(48)) for _ in range(100)]
e = [seg(s) for s in ctrl]; r = [seg(s) for s in rnd]
print("ciphertext %.1f" % seg(lm.CT))
print("English controls: mean %.1f min %.1f max %.1f" % (statistics.mean(e), min(e), max(e)))
print("uniform random: mean %.1f min %.1f max %.1f (unsegmentable %d/100)" % (
    statistics.mean([x for x in r if x > -1e17]), min(r), max(r), sum(x < -1e17 for x in r)))
