# Sliding-window autocorrelation (fraction c[i]==c[i+k]) for chapter-8 letters; prints best lags per window.
import json, sys
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 158<=s['page']<=186)
L = [ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()]
W = 600
for st in range(0, len(L)-W, 600):
    seg = L[st:st+W]
    sc = []
    for k in range(1, 40):
        m = sum(1 for i in range(len(seg)-k) if seg[i]==seg[i+k])/(len(seg)-k)
        sc.append((m, k))
    sc.sort(reverse=True)
    print(st, " ".join(f"{k}:{m:.2f}" for m,k in sc[:5]), "".join(chr(97+c) for c in seg[:48]))
