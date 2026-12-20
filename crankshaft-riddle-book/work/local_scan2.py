# Look for English-like text under a short periodic key: lag-k coincidence ~1.7x in 1000-letter windows (k=1..30).
import json, sys
import numpy as np
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 3 <= s['page'] <= 222)
L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
W, step = 1000, 250
rows = []
for st in range(0, len(L)-W, step):
    seg = L[st:st+W]
    rates = [(np.mean(seg[k:] == seg[:-k])*26, k) for k in range(1, 31)]
    r, k = max(rates)
    rows.append((r, st, k))
rows.sort(reverse=True)
print("top windows (rate, start, lag):", [(round(r,2), s, k) for r, s, k in rows[:25]])
# Also compare with expectation: max of 30 lags for random ~ 1+2.3*0.16
