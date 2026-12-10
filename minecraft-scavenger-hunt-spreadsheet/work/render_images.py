#!/usr/bin/env python3
"""Make img/sheet-full.png (Google's own PDF render, pages stacked) and
img/blocks-overview.png (the ten blocks side by side, from transcription.json).
Needs Pillow and poppler's pdftoppm.  Run from the report folder."""
import json, os, subprocess, tempfile
from PIL import Image, ImageChops, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)

# 1. stack the PDF pages, cropped to their content
with tempfile.TemporaryDirectory() as td:
    subprocess.run(["pdftoppm", "-r", "150", "-png",
                    os.path.join(ROOT, "source", "sheet-google-export.pdf"), os.path.join(td, "p")], check=True)
    crops = []
    for name in sorted(os.listdir(td)):
        im = Image.open(os.path.join(td, name)).convert("RGB")
        bbox = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
        crops.append(im.crop(bbox))
    w = max(c.width for c in crops)
    out = Image.new("RGB", (w + 24, sum(c.height for c in crops) + 24), "white")
    y = 12
    for c in crops:
        out.paste(c, (12, y)); y += c.height
    out.save(os.path.join(ROOT, "img", "sheet-full.png"), optimize=True)

# 2. the ten blocks side by side
data = json.load(open(os.path.join(ROOT, "transcription.json")))
rows = data["rows"]
CW, RH, GAP, M, PER = 16, 16, 22, 18, 5      # five blocks per row, two rows
blocks = data["blocks"]
height = max(b["rows"][1] - b["rows"][0] + 1 for b in blocks)
W = M * 2 + PER * 10 * CW + (PER - 1) * GAP
H = M * 2 + 2 * height * RH + GAP
im = Image.new("RGB", (W, H), (251, 250, 247))
d = ImageDraw.Draw(im)
col = {"#": (0, 0, 0), "-": (217, 217, 217), "o": (255, 255, 255)}
for bi, b in enumerate(blocks):
    x0 = M + (bi % PER) * (10 * CW + GAP)
    top = M + (bi // PER) * (height * RH + GAP)
    for k, r in enumerate(range(b["rows"][0], b["rows"][1] + 1)):
        line = rows[str(r)]
        y0 = top + k * RH
        for c, ch in enumerate(line):
            d.rectangle([x0 + c * CW, y0, x0 + (c + 1) * CW - 1, y0 + RH - 1], fill=col.get(ch, (255, 255, 255)))
            if ch == "-":
                d.rectangle([x0 + c * CW, y0, x0 + (c + 1) * CW - 1, y0 + RH - 1], outline=(190, 190, 190))
    bh = (b["rows"][1] - b["rows"][0] + 1) * RH
    d.rectangle([x0 - 1, top - 1, x0 + 10 * CW, top + bh], outline=(0, 0, 0), width=2)
im.save(os.path.join(ROOT, "img", "blocks-overview.png"), optimize=True)
print("ok", out.size, im.size)
