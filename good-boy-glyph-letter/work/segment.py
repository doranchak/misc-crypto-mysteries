"""Segment the post image into text lines and glyph boxes.

Usage: python3.11 -I work/segment.py <report_dir>
Writes results/segments.json: list of lines, each a list of boxes [x0,y0,x1,y1]
(glyphs, punctuation included), plus the moon emoji box.
"""
import sys, json
import numpy as np
from PIL import Image

root = sys.argv[1]
im = Image.open(f"{root}/src/blro6fzvhv7i1.jpeg").convert("RGB")
a = np.asarray(im).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
gray = (r + g + b) / 3
sat = a.max(axis=2) - a.min(axis=2)
ink = (gray < 150) & (sat < 60)          # black strokes
gold = (sat > 60) & (gray < 230)          # the crescent-moon emoji
# ignore the black bar at the very bottom of the screenshot
H, W = ink.shape
ink[H - 12:, :] = False

rows = ink.sum(axis=1)
lines = []
y = 0
while y < H:
    if rows[y] > 0:
        y0 = y
        while y < H and rows[y] > 0:
            y += 1
        lines.append((y0, y))
    y += 1
# merge line fragments closer than 6 px (dots under letters, apostrophes)
merged = []
for l in lines:
    if merged and l[0] - merged[-1][1] < 6:
        merged[-1] = (merged[-1][0], l[1])
    else:
        merged.append(l)
lines = [l for l in merged if l[1] - l[0] >= 3]

out = []
for (y0, y1) in lines:
    band = ink[y0:y1]
    cols = band.sum(axis=0)
    runs = []
    x = 0
    while x < W:
        if cols[x] > 0:
            x0 = x
            while x < W and cols[x] > 0:
                x += 1
            runs.append([x0, x])
        x += 1
    boxes = []
    for x0, x1 in runs:
        sub = band[:, x0:x1]
        ys = np.where(sub.any(axis=1))[0]
        boxes.append([int(x0), int(y0 + ys[0]), int(x1), int(y0 + ys[-1] + 1)])
    out.append({"y0": int(y0), "y1": int(y1), "boxes": boxes})

gy, gx = np.where(gold)
moon = [int(gx.min()), int(gy.min()), int(gx.max() + 1), int(gy.max() + 1)] if len(gx) else None
json.dump({"lines": out, "moon": moon}, open(f"{root}/results/segments.json", "w"), indent=0)
for i, l in enumerate(out):
    widths = [b[2] - b[0] for b in l["boxes"]]
    print(i, l["y0"], l["y1"], len(l["boxes"]), "w:", min(widths), max(widths))
print("moon", moon)
