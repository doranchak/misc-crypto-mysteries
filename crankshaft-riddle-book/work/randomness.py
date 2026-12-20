# Randomness checks of the body letters per chapter: IC, bigram chi2, lag coincidences, and cross-chapter alignment (key reuse).
import json, sys, collections, math
import numpy as np
S = json.load(open(sys.argv[1]))
chap_start = [3, 28, 48, 67, 89, 114, 141, 158, 186, 223]
chap = {}
for k in range(9):
    txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and chap_start[k] <= s['page'] < chap_start[k+1])
    chap[k+1] = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
for k, L in chap.items():
    n = len(L); c = np.bincount(L, minlength=26)
    ic = (c*(c-1)).sum()/(n*(n-1))*26
    bg = np.zeros((26,26)); np.add.at(bg, (L[:-1], L[1:]), 1)
    e = (n-1)/676; chi = ((bg-e)**2/e).sum()
    lag = [np.mean(L[:-d]==L[d:])*26 for d in (1,2,3,6)]
    print(f"ch{k} n={n} IC={ic:.3f} bigram_chi2={chi:.0f} (df 675) lagIC1,2,3,6=" + " ".join(f"{x:.3f}" for x in lag))
# cross-chapter: best alignment coincidence (x26) for offsets -200..200
keys = [k for k in chap if k != 8]
best = []
for a in keys:
    for b in keys:
        if a >= b: continue
        A, B = chap[a], chap[b]
        m = min(len(A), len(B)) - 400
        for off in range(-200, 201):
            if off >= 0: x = A[off:off+m]; y = B[:m]
            else: x = A[:m]; y = B[-off:-off+m]
            r = np.mean(x == y)*26
            best.append((r, a, b, off))
best.sort(reverse=True)
print("top cross-chapter coincidences:", [(round(r,3),a,b,o) for r,a,b,o in best[:6]])
