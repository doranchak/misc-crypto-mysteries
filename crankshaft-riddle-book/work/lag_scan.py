# For each chapter, scan lags k=1..K: mean circular distance between L[i] and L[i+k]; smooth data under a period-k key gives low values.
import json, sys
import numpy as np
S = json.load(open(sys.argv[1]))
K = int(sys.argv[2])
chap_start = [3, 28, 48, 67, 89, 114, 141, 158, 186, 223]
for k in range(9):
    txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and chap_start[k] <= s['page'] < chap_start[k+1])
    L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
    if k == 7: L = L[:7263]
    res = []
    for lag in range(1, K):
        d = (L[lag:] - L[:-lag]) % 26
        d = np.minimum(d, 26-d)
        res.append((d.mean(), lag))
    res.sort()
    print(f"ch{k+1} n={len(L)} lowest:", [(round(m,3), l) for m, l in res[:5]], "expected ~6.5")
