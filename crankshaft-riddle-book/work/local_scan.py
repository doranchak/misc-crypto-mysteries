# Sliding-window scan of the whole body for local structure: lag-k coincidence (k=1..40) and plain IC in 400-letter windows.
import json, sys
import numpy as np
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 3 <= s['page'] <= 222)
L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
W, step = 400, 100
hits = []
for st in range(0, len(L)-W, step):
    seg = L[st:st+W]
    c = np.bincount(seg, minlength=26); ic = (c*(c-1)).sum()/(W*(W-1))*26
    best = max(((np.mean(seg[k:] == seg[:-k])*26, k) for k in range(1, 41)))
    if ic > 1.35 or best[0] > 2.0:
        hits.append((st, round(ic, 2), round(best[0], 2), best[1]))
print(len(L), "letters; flagged windows (outside ch8 image expected):")
prev = -1e9
for h in hits:
    if h[0] - prev > 300: print(h)
    prev = h[0]
