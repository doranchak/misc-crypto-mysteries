"""Find glyph boxes in each text line of the photo (connected components,
merged by x-overlap). Writes results/glyph_boxes.json and an annotated
preview for checking. Run: python3.11 work/segment.py (from the report folder)."""
import json, sys, cv2, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
img = cv2.imread(str(ROOT / 'src/thing-i-made.png'))
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
ink = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 75, 25)

S = 4208 / 1300  # preview -> full scale
# line regions in preview coordinates (x0, y0, x1, y1); rotated = read top->bottom
LINES = {
  'B1': (212, 150, 432, 190),   # speech bubble line 1
  'B2': (212, 190, 425, 216),
  'B3': (212, 216, 300, 246),
  'L1': (182, 372, 300, 402),   # left "- ..." signature lines
  'L2': (192, 405, 372, 440),
  'L3': (188, 440, 365, 472),
  'R1': (872, 392, 1015, 431),  # "Created by a ..."
  'R2': (872, 430, 1050, 470),
  'U1': (535, 508, 812, 541),   # under the drawing
  'U2': (583, 540, 838, 582),
  'E1': (1160, 105, 1262, 295), # rotated word at right edge
}

# pencil word at the right edge is faint: separate, more sensitive threshold
ink_faint = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 75, 8)
PAD = 40  # look this far outside the region; keep components whose centre is inside

def boxes_for(name, reg):
    x0, y0, x1, y1 = [int(round(v * S)) for v in reg]
    src = ink_faint if name.startswith('E') else ink
    X0, Y0 = max(0, x0 - PAD), max(0, y0 - PAD)
    sub = src[Y0:y1 + PAD, X0:x1 + PAD]
    sub = cv2.morphologyEx(sub, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    if name.startswith('E'):
        sub = cv2.dilate(sub, np.ones((5, 5), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(sub, 8)
    comps = []
    for i in range(1, n):
        if st[i][4] < 120: continue
        cx, cy = cen[i][0] + X0, cen[i][1] + Y0
        if x0 <= cx < x1 and y0 <= cy < y1:
            c = st[i].copy(); c[0] += X0 - x0; c[1] += Y0 - y0; comps.append(c)
    rot = name.startswith('E')
    a0, a1 = (1, 3) if rot else (0, 2)  # axis along reading direction
    items = sorted([[c[a0], c[a0] + c[a1], c] for c in comps], key=lambda t: t[0])
    merged = []
    for lo, hi, c in items:
        if merged and lo < merged[-1][1] - (0 if name.startswith('E') else 4) + (25 if name.startswith('E') else 0):
            m = merged[-1]; m[1] = max(m[1], hi); m[2].append(c)
        else:
            merged.append([lo, hi, [c]])
    out = []
    for lo, hi, cs in merged:
        bx0 = min(c[0] for c in cs); by0 = min(c[1] for c in cs)
        bx1 = max(c[0] + c[2] for c in cs); by1 = max(c[1] + c[3] for c in cs)
        out.append([int(x0 + bx0), int(y0 + by0), int(x0 + bx1), int(y0 + by1)])
    return out

res = {k: boxes_for(k, v) for k, v in LINES.items()}
(ROOT / 'results').mkdir(exist_ok=True)
json.dump(res, open(ROOT / 'results/glyph_boxes_auto.json', 'w'), indent=1)
vis = img.copy()
for k, bl in res.items():
    for i, (a, b, c, d) in enumerate(bl):
        cv2.rectangle(vis, (a, b), (c, d), (0, 0, 255), 3)
        cv2.putText(vis, f'{k}.{i}', (a, b - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)
    print(k, len(bl), [(b[2]-b[0], b[3]-b[1]) for b in bl])
cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'results/annot.jpg'), vis)
