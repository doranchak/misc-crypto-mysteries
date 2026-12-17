"""Round 2: is there a message in the 18 filler letters?  Best 5-gram score over all
26 Caesar shifts of the filler (row order and column-reading order, forward and
reversed) vs the same search on 200 random 18-letter strings.  Scores/keys only.
usage: python3.11 round2_filler_check.py -> results/round2_filler_check.txt"""
import random, statistics
import lm
A = lm.A
def sh(s, k): return ''.join(A[(A.index(c) + k) % 26] for c in s)
forms = {'rows': 'GWWGILHJJGIMXYWZEH', 'cols': 'GGWIWMGXIYLWHZJEJH'}
best = []
for n, f in forms.items():
    for rev in (0, 1):
        t = f[::-1] if rev else f
        for k in range(26):
            best.append((lm.score(sh(t, k)), n, rev, k))
best.sort(reverse=True)
r = random.Random(3); mx = []
for _ in range(200):
    f = ''.join(r.choice(A) for _ in range(18)); g = []
    for rev in (0, 1):
        t = f[::-1] if rev else f
        g += [lm.score(sh(t, k)) for k in range(26)]
    mx.append(max(g))
out = "filler best (score, order, reversed, shift): %s\nnull: random 18-letter strings, max over 52 tries each: mean %.1f max %.1f\n" % (best[:4], statistics.mean(mx), max(mx))
open("../results/round2_filler_check.txt", "w").write(out); print(out)
