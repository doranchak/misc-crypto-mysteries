# Crop the page into 4 x-segments x groups of 4 lines, upscaled, with line labels
import sys, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB')
pk = json.load(open(sys.argv[2]))
L = pk["430-1080"]; R = pk["2230-2900"]
assert len(L) == len(R) == 27
xl, xr = 755, 2565
def yc(i, x):
    return L[i] + (R[i] - L[i]) * (x - xl) / (xr - xl)
segs = [(430, 1080), (1030, 1680), (1630, 2280), (2230, 2900)]
outdir = sys.argv[3]; os.makedirs(outdir, exist_ok=True)
sc = 1.8
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 28)
for g in range(0, 27, 4):
    lines = list(range(g, min(g + 4, 27)))
    for s, (x0, x1) in enumerate(segs):
        xm = (x0 + x1) / 2
        ys = [yc(i, xm) for i in lines]
        y0 = int(min(ys) - 80); y1 = int(max(ys) + 80)
        c = im.crop((x0, y0, x1, y1))
        c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
        d = ImageDraw.Draw(c)
        for i, y in zip(lines, ys):
            d.text((2, (y - y0) * sc - 14), str(i + 1), fill=(255, 0, 0), font=font)
        c.save(f"{outdir}/L{g+1:02d}_s{s+1}.jpg", quality=90)
