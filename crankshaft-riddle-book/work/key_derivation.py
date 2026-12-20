# Re-derive the period-6 key and the row width from the 22,500 image letters alone.
# usage: python -I key_derivation.py ../results/ch8_image_letters.txt
import sys
import numpy as np
txt = open(sys.argv[1]).read().strip()
L = np.array([ord(c) - 97 for c in txt if 'a' <= c <= 'z'])
print("letters:", len(L))
# 1) period: coincidence rate at lag k (x26 = ratio to random)
for k in (1, 2, 3, 4, 5, 6, 12, 150):
    print(f"lag {k:3d}: coincidence x26 = {26*np.mean(L[k:] == L[:-k]):.2f}")
# 2) relative shifts: align each phase's letter histogram with phase 0 (cyclic cross-correlation)
H = [np.bincount(L[j::6], minlength=26).astype(float) for j in range(6)]
rel = []
for j in range(6):
    sc = [np.dot(np.roll(H[0], s), H[j]) for s in range(26)]
    rel.append(int(np.argmax(sc)))
print("relative shifts vs phase 0:", rel)
# 3) absolute offset: the true gray-level histogram has an (almost) empty bin where white wraps to black;
#    try all 26 global offsets and take the one that puts the emptiest bin at value 25 (the a=black ... z=white reading)
for g in range(26):
    key = (np.array(rel) + g) % 26
    v = (L - key[np.arange(len(L)) % 6]) % 26
    h = np.bincount(v, minlength=26)
    if h[25] == h.min():
        print("global offset", g, "key =", "".join(chr(97 + k) for k in key), " emptiest bin at 25, count", h[25])
        print("value histogram:", h.tolist())
        break
# 4) row width: mean |difference| between pixel i and pixel i+w (small = same column of a picture)
for w in (148, 149, 150, 151, 152, 300):
    d = np.abs(v[w:] - v[:-w])
    print(f"width {w}: mean |v[i]-v[i+w]| = {d.mean():.2f}")
best = min(range(20, 400), key=lambda w: np.abs(v[w:] - v[:-w]).mean())
print("best width in 20..399:", best, " (22500 = 150 x 150)")
