# Max lag-k (k=1..30) coincidence rate in 1000-letter windows (step 250) OUTSIDE the decoded picture stretch.
# usage: python -I local_scan_outside.py spans.json
import json, sys
import numpy as np
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text'] + '\n' for s in S if s.get('size') == 11.0 and s.get('font') == 'TimesNewRomanPSMT' and 3 <= s['page'] <= 222)
L = np.array([ord(c.lower()) - 97 for c in txt if c.isascii() and c.isalpha()])
IMG0, IMG1 = 167796, 167796 + 22500     # picture letters, as book-wide indices
W, step = 1000, 250; best = (0, 0, 0); n = 0
for st in range(0, len(L) - W, step):
    if st + W > IMG0 and st < IMG1: continue
    seg = L[st:st + W]; n += 1
    for k in range(1, 31):
        r = np.mean(seg[k:] == seg[:-k]) * 26
        if r > best[0]: best = (r, st, k)
print("windows outside picture:", n, "tests:", n * 30, "max rate x26: %.2f at start %d lag %d" % best)
print("expected max for random letters over that many tests: about 1.65")
# follow-up on the best window: IC of its period-k columns (English under a period-k key would give ~1.7x)
r, st, k = best
seg = L[st:st + W]
cols = [np.bincount(seg[j::k], minlength=26) for j in range(k)]
ic = np.mean([(x * (x - 1)).sum() / (x.sum() * (x.sum() - 1)) * 26 for x in cols])
print("best window, period-%d column IC x26: %.2f" % (k, ic))
