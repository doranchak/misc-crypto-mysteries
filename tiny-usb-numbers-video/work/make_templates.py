import cv2, numpy as np, pickle, sys
sys.path.insert(0, 'work')
from ocr_lib import *
img = cv2.imread(sys.argv[1]); g = ink(img)
B = [b for b in bands(g) if b[2]]
truth = [
 "13 20 5 23 13 4 5 24 9 4 5 24 13 20 1 23 13 3 1 24 13 20 1 23 13 20 5 7 13 20 5 24 13 4 1 24 9 4",
 "5 24 13 4 1 24 13 3 1 24 13 20 1 23 13 4 1 7 13 20 5 23 13 4 5 24 9 4 5 24 13 4 1 23 13 19 1 24",
 "13 20 1 23 13 20 5 7 13 20 5 23 13 4 1 23 9 4 5 24 13 4 1 24 13 19 1 24 13 20 5 23 13 4 5 7 13",
]
T = {}
for (a, b, _), line in zip(B[:3], truth):
    digits = list(line.replace(' ', ''))
    rs = runs(g, a, b); k = 0
    for x0, x1, crop in rs:
        w = x1 - x0
        n = 2 if w >= 32 else 1
        lab = ''.join(digits[k:k + n]); k += n
        T.setdefault(lab, []).append(crop)
    assert k == len(digits), (k, len(digits))
T = {k: v[:4] for k, v in T.items()}
print(sorted((k, len(v), [t.shape[1] for t in v]) for k, v in T.items()))
pickle.dump(T, open(sys.argv[2], 'wb'))
