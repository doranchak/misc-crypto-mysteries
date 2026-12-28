"""Binarize the whiteboard photo (adaptive threshold) and print row-projection peaks (text lines)."""
import sys, cv2, numpy as np
src = sys.argv[1]; out = sys.argv[2]
g = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
bg = cv2.medianBlur(g, 61)
d = cv2.subtract(bg, g)            # ink darker than local background
b = (d > 40).astype(np.uint8) * 255
b = cv2.morphologyEx(b, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
cv2.imwrite(out, b)
prof = (b[:, 300:3700] > 0).sum(1)
sm = np.convolve(prof, np.ones(25) / 25, 'same')
inline = sm > 60
runs = []; s = None
for y, v in enumerate(inline):
    if v and s is None: s = y
    if not v and s is not None: runs.append((s, y)); s = None
print([r for r in runs if r[1] - r[0] > 30])
