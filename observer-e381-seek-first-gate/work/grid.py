# Sample the QR module grid from the posted image.
import cv2, numpy as np, sys, json
img = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
b = (img < 128).astype(np.uint8)
ys, xs = np.nonzero(b)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
print("extent", x0, x1, y0, y1, x1-x0+1, y1-y0+1)
# finder width: first row run length of dark at top-left
row = b[y0+2, x0:x0+200]
run = np.argmax(row == 0)
print("first dark run", run)
best = None
for v in range(1, 41):
    n = 17 + 4*v
    mw = (x1-x0+1)/n; mh = (y1-y0+1)/n
    # sample centers; score = mean distance from 0/1 in 5x5 window
    g = np.zeros((n, n)); conf = []
    for r in range(n):
        for c in range(n):
            cy = y0 + (r+0.5)*mh; cx = x0 + (c+0.5)*mw
            win = b[int(cy-mh*0.25):int(cy+mh*0.25)+1, int(cx-mw*0.25):int(cx+mw*0.25)+1]
            m = win.mean(); g[r, c] = m; conf.append(min(m, 1-m))
    s = np.mean(conf)
    if best is None or s < best[0]: best = (s, v, n, g)
    if s < 0.05: print(v, n, round(s, 4), round(mw, 2))
s, v, n, g = best
print("best version", v, n, s)
G = (g > 0.5).astype(int)
amb = np.argwhere(np.abs(g-0.5) < 0.3)
print("ambiguous modules", len(amb))
json.dump({"version": v, "n": n, "grid": G.tolist()}, open(sys.argv[2], "w"))
