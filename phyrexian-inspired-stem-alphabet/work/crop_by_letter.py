# Crop every instance of the given glyph classes, grouped by the Latin letter the aligned reading gives it.
# Usage: python crop_by_letter.py STRIPDIR TRANS READING OUT.png CLASS [CLASS...]
import cv2, numpy as np, sys
from align_latin import align_all
S, TR, RD, OUT = sys.argv[1:5]; classes = sys.argv[5:]
pairs = align_all(TR, RD)       # list of (page, line, idx, x, glyph, letter)
strips = {}
W, Hh = 110, 170
groups = {}
for pg, ln, idx, x, g, l in pairs:
    if g in classes: groups.setdefault((g, l), []).append((pg, ln, idx, x))
rows = []
for (g, l), L in sorted(groups.items(), key=lambda kv: (kv[0][0], -len(kv[1]))):
    tiles = []
    for pg, ln, idx, x in L:
        if (pg, ln) not in strips: strips[(pg, ln)] = cv2.imread('%s/%s_L%02d.png' % (S, pg, ln))
        s = strips[(pg, ln)]; x0 = max(0, x - W // 2); t = s[25:25 + Hh, x0:x0 + W].copy()
        if t.shape[1] < W: t = np.hstack([t, np.full((t.shape[0], W - t.shape[1], 3), 255, np.uint8)])
        cv2.putText(t, '%s%d.%d' % (pg[1], ln, idx), (2, Hh - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 255), 1)
        tiles.append(t)
    hdr = np.full((28, W * 12, 3), 255, np.uint8)
    cv2.putText(hdr, '%s -> %s  (%d)' % (g, l, len(L)), (4, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    rows.append(hdr)
    for k in range(0, len(tiles), 12):
        r = tiles[k:k + 12]
        while len(r) < 12: r.append(np.full((Hh, W, 3), 255, np.uint8))
        rows.append(np.hstack(r))
cv2.imwrite(OUT, np.vstack(rows))
