"""List connected ink components of the posted image (for glyph boxes)."""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
# adaptive threshold handles the uneven paper lighting
bw = cv2.adaptiveThreshold(im, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 25)
bw = cv2.morphologyEx(bw, cv2.MORPH_OPEN, np.ones((3,3), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(bw, 8)
rows = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a < 40: continue
    rows.append((y + h//2, x, y, w, h, a))
rows.sort(key=lambda r: (r[0]//60, r[1]))
for r in rows:
    print("x=%d y=%d w=%d h=%d area=%d" % (r[1], r[2], r[3], r[4], r[5]))
