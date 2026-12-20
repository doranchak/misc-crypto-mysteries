# Per-glyph ink colour on the rectified card: do some characters use a different ink?
import sys; sys.path.insert(0, sys.argv[2])
import cv2, numpy as np
from grid import ROWS
im = cv2.imread(sys.argv[1]).astype(float)
H, W = im.shape[:2]
xs = np.linspace(187, 1935, 14); ys = np.linspace(142, 1327, 7)
gray = im.mean(2)
res = []
for r in range(7):
    line = []
    for c in range(14):
        x, y = int(xs[c]), int(ys[r])
        cell = im[y-70:y+70, x-60:x+60]; g = gray[y-70:y+70, x-60:x+60]
        bg = np.median(cell.reshape(-1, 3), axis=0)
        ink = cell[g < np.percentile(g, 8)]
        m = ink.mean(0)  # BGR
        # redness of ink relative to background
        rel = (m - bg)
        res.append((r, c, ROWS[r][c], m[2], m[1], m[0], m[2]-m[1], bg[2]-bg[1]))
        line.append(f"{ROWS[r][c]}:{m[2]-m[1]:4.1f}")
    print(" ".join(line))
a = np.array([x[6] for x in res]); print("R-G ink diff: mean %.2f sd %.2f min %.2f max %.2f" % (a.mean(), a.std(), a.min(), a.max()))
b = np.array([x[3]+x[4]+x[5] for x in res]); print("ink brightness sd", b.std()/3)
