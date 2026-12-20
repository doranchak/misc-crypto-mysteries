# Look for binary images/data hidden in a single bit of the letters (bit planes of a=0..z=25, parity, a-m vs n-z, vowels)
# by checking autocorrelation of the bit stream at lags 1..2000 in each chapter (random -> ~0.5 agreement).
import json, sys
import numpy as np
S = json.load(open(sys.argv[1]))
chap_start = [3, 28, 48, 67, 89, 114, 141, 158, 186, 223]
feats = {f"bit{b}": (lambda L, b=b: (L >> b) & 1) for b in range(5)}
feats["half"] = lambda L: (L >= 13).astype(int)
feats["vowel"] = lambda L: np.isin(L, [0, 4, 8, 14, 20]).astype(int)
for k in range(9):
    txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and chap_start[k] <= s['page'] < chap_start[k+1])
    L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
    if k == 7: L = L[:7263]
    worst = []
    for name, f in feats.items():
        b = f(L)
        p = b.mean()
        exp = p*p + (1-p)*(1-p)
        for lag in range(1, 2001):
            a = np.mean(b[lag:] == b[:-lag])
            z = (a - exp) / np.sqrt(exp*(1-exp)/(len(b)-lag))
            worst.append((z, name, lag))
    worst.sort(reverse=True)
    print(f"ch{k+1}: top z", [(round(z,1), n, l) for z, n, l in worst[:4]])
