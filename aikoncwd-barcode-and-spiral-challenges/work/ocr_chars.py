"""OCR every full glyph with tesseract (single-char mode, hex whitelist) and write a per-label contact sheet."""
import sys, json, subprocess, os, tempfile
import numpy as np
from PIL import Image, ImageOps, ImageDraw

src, glyphs_json, out_json, sheet = sys.argv[1:5]
im = Image.open(src).convert("L")
meta = json.load(open(glyphs_json))
tmp = tempfile.mkdtemp()
for k, m in enumerate(meta):
    if not m["full"]:
        m["ocr"] = "?"; continue
    c = im.crop((m["x0"] - 1, m["y0"] - 1, m["x1"] + 1, m["y1"] + 1))
    c = c.resize((c.width * 6, c.height * 6), Image.LANCZOS)
    c = ImageOps.expand(c, border=30, fill=255)
    p = os.path.join(tmp, "c.png"); c.save(p)
    r = subprocess.run(["tesseract", p, "stdout", "--psm", "10", "-c", "tessedit_char_whitelist=0123456789ABCDEF"],
                       capture_output=True, text=True).stdout.strip()
    m["ocr"] = r[:1] if r else "?"
json.dump(meta, open(out_json, "w"))
labels = sorted(set(m["ocr"] for m in meta if m["full"]))
from collections import Counter
print(Counter(m["ocr"] for m in meta if m["full"]))
S = 3
per = {l: [m for m in meta if m["full"] and m["ocr"] == l] for l in labels}
maxn = max(len(v) for v in per.values())
cols = 40
rows = sum((len(v) + cols - 1) // cols for v in per.values())
cw, ch = 14 * S + 3, 16 * S + 3
img = Image.new("RGB", (30 + cols * cw, rows * ch + 10), "white"); d = ImageDraw.Draw(img)
r = 0
for l in labels:
    v = per[l]
    for k, m in enumerate(v):
        if k % cols == 0:
            d.text((5, r * ch + 15), l, fill="red"); rr = r; r += 1
        c = im.crop((m["x0"] - 1, m["y0"] - 1, m["x0"] + 13, m["y0"] + 15)).resize((14 * S, 16 * S), Image.NEAREST)
        img.paste(c, (30 + (k % cols) * cw, (r - 1) * ch + 5))
img.save(sheet)
