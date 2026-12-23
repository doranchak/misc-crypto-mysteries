# Connected-component listing of ink blobs in the wall photo (for glyph/word boxes)
import sys, json
import numpy as np, cv2
src = sys.argv[1]
im = cv2.imread(src)
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
bg = cv2.GaussianBlur(g, (0, 0), 25)
d = bg - g  # ink darker than local background
mask = (d > 35).astype(np.uint8)
# restrict to writing area
H, W = mask.shape
roi = np.zeros_like(mask); roi[150:720, 50:740] = 1
mask &= roi
n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
out = []
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if a < 6: continue
    out.append(dict(i=int(i), x=int(x), y=int(y), w=int(w), h=int(h), a=int(a), cx=float(cent[i][0]), cy=float(cent[i][1])))
out.sort(key=lambda r: (r['cy'], r['cx']))
for r in out: print(r)
cv2.imwrite(sys.argv[2], mask * 255)
json.dump(out, open(sys.argv[3], 'w'))
