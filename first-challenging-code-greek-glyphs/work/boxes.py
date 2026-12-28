"""Glyph bounding boxes on the original image: connected components, assigned to lines by centroid,
merged when they overlap horizontally (dots over u̇ / i / j). Writes results/boxes.json and a sheet of
masked glyph cut-outs (only each sign's own ink, so neighbours do not leak in): img/glyph_sheet.png + results/sheet.json.
Usage: python3.11 -I boxes.py IMAGE OUTDIR_ROOT"""
import sys, os, json
import numpy as np, cv2
from PIL import Image
img_path, root = sys.argv[1], sys.argv[2]
im = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
bw = (im < 128).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(bw, 8)
LC = [62, 145, 238, 330, 410, 500, 590, 662, 745]   # line centre y, read off the line crops
lines = [[] for _ in LC]
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a < 15 or y + h <= 8: continue  # skip noise and the cut-off stroke on the top edge
    li = int(np.argmin([abs(y + h / 2 - c) for c in LC]))
    lines[li].append([int(x), int(y), int(x + w), int(y + h), [i]])
boxes, members = [], []
for li, comps in enumerate(lines):
    comps.sort()
    merged = []
    for b in comps:
        if merged:
            m = merged[-1]
            ov = min(m[2], b[2]) - max(m[0], b[0])
            if ov > 0.4 * min(m[2] - m[0], b[2] - b[0]):
                merged[-1] = [min(m[0], b[0]), min(m[1], b[1]), max(m[2], b[2]), max(m[3], b[3]), m[4] + b[4]]; continue
        merged.append(b)
    boxes.append([b[:4] for b in merged]); members.append([b[4] for b in merged])
    print(li + 1, len(merged))
json.dump(boxes, open(os.path.join(root, 'results/boxes.json'), 'w'))
# masked sheet: one cell per glyph occurrence, in reading order
gray = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
cells, sheet_pos = [], []
for bl, ml in zip(boxes, members):
    row = []
    for b, mem in zip(bl, ml):
        x0, y0, x1, y1 = b
        mask = np.isin(lab[y0:y1, x0:x1], mem)
        # soft edge: keep anti-aliased ink next to the component
        dil = cv2.dilate(mask.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        alpha = np.where(dil, 255 - gray[y0:y1, x0:x1], 0).astype(np.uint8)
        rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); rgba[..., 3] = alpha
        row.append(rgba)
    cells.append(row)
PAD = 3
W = 1400
x = y = 0; rowh = 0; placed = []
for row in cells:
    prow = []
    for c in row:
        h, w = c.shape[:2]
        if x + w + 2 * PAD > W: x = 0; y += rowh; rowh = 0
        prow.append([x, y, w + 2 * PAD, h + 2 * PAD]); x += w + 2 * PAD; rowh = max(rowh, h + 2 * PAD)
    placed.append(prow)
H = y + rowh
sheet = np.zeros((H, W, 4), np.uint8)
for row, prow in zip(cells, placed):
    for c, (px, py, pw, ph) in zip(row, prow):
        h, w = c.shape[:2]; sheet[py + PAD:py + PAD + h, px + PAD:px + PAD + w] = c
Image.fromarray(sheet, 'RGBA').save(os.path.join(root, 'img/glyph_sheet.png'), optimize=True)
json.dump({'w': W, 'h': H, 'cells': placed}, open(os.path.join(root, 'results/sheet.json'), 'w'))
print('sheet', W, H)
