# Lay the recreated "Uncle Gepetto" cardboard grille (dagmartimler.com scan 3.png)
# over the recreated message card (2.png, same 1122x827 frame) and read the windows.
import sys, json
sys.path.insert(0, sys.argv[1])
import cv2, numpy as np
from grid import ROWS
src = sys.argv[2]
card = cv2.imread(src + "/2.jpg")
gr = cv2.imread(src + "/3.png")
bg = np.array([9, 178, 250])  # BGR orange of the grille card
diff = np.abs(gr.astype(int) - bg).sum(2)
hsv = cv2.cvtColor(gr, cv2.COLOR_BGR2HSV)
# coloured frame pixels: saturated, not orange background, not white margin, not black text
frame = ((diff > 120) & (hsv[:, :, 1] > 80) & (hsv[:, :, 2] > 120)).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(frame)
boxes = []
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if w > 80 and h > 50:
        col = gr[lab == i].mean(0)[::-1].round().astype(int).tolist()
        boxes.append((x, y, w, h, col))
boxes.sort(key=lambda b: (round(b[1] / 60), b[0]))
# glyph centres on the card: dark pixels, grouped per cell of a 7x14 lattice
g = cv2.cvtColor(card, cv2.COLOR_BGR2GRAY)
ink = (g < 110).astype(np.uint8)
n2, lab2, st2, ce2 = cv2.connectedComponentsWithStats(ink)
pts = [(ce2[i][0], ce2[i][1]) for i in range(1, n2) if st2[i][4] > 150]
ys = np.array([p[1] for p in pts]); xs = np.array([p[0] for p in pts])
# cluster rows and columns
def clusters(v, k):
    v = np.sort(v); gaps = np.argsort(np.diff(v))[-(k - 1):]
    cuts = sorted(gaps)
    groups = np.split(v, [c + 1 for c in cuts])
    return [float(np.median(gp)) for gp in groups]
rowc = clusters(ys, 7); colc = clusters(xs, 14)
print("row centres", [round(r) for r in rowc]); print("col centres", [round(c) for c in colc])
mask = [[0] * 14 for _ in range(7)]
for (x, y, w, h, col) in boxes:
    for r in range(7):
        for c in range(14):
            if x < colc[c] < x + w and y < rowc[r] < y + h:
                mask[r][c] = 1
out = []
for r in range(7):
    print("".join(ROWS[r][c] if mask[r][c] else "." for c in range(14)))
    out.append("".join(ROWS[r][c] for c in range(14) if mask[r][c]))
print("boxes:", len(boxes))
for b in boxes: print(b)
print("READ:", " / ".join(out))
json.dump({"mask": mask, "boxes": [list(map(int, b[:4])) + [b[4]] for b in boxes],
           "rowc": rowc, "colc": colc}, open(sys.argv[3], "w"), indent=1)
