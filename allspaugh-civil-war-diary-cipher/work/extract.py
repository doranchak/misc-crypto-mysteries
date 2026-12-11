#!/usr/bin/env python3
"""Find the yellow-highlighted coded passages in "Diary Scans - Compiled.pdf"
and export the page images and enhanced passage crops used by the report.

usage: extract.py PATH/TO/Diary_Scans_Compiled.pdf [WORKDIR]

1. Renders every page at 300 dpi with pdftoppm (cached in WORKDIR/hi/).
2. Marks highlighter-yellow pixels (R,G > 170, B < 150, (R+G)/2 - B > 70),
   opens and dilates the mask, and keeps blobs with >= 1500 yellow pixels.
   Each blob is one highlighted passage (or one line of one).
3. Writes results/boxes.json (page, k, x, y, w, h in 300-dpi pixels),
   img/pages/pNN.jpg (1200 px wide) and img/passages/pNN_KK.jpg.
   Passage crops are "enhanced": min(R,G) makes the yellow highlight as
   bright as the paper, then a 60..200 contrast stretch.
"""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
pdf = sys.argv[1]
work = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "_render")
hi = os.path.join(work, "hi")
os.makedirs(hi, exist_ok=True)
if not glob.glob(hi + "/p-*.png"):
    subprocess.run(["pdftoppm", "-r", "300", "-png", pdf, hi + "/p"], check=True)

PAD = 25
PAGE_W = 1200
FALSE_POSITIVE = {(1, 2)}  # highlighter touching the English word "large"

def enhance(im):
    a = np.asarray(im.convert("RGB")).astype(float)
    g = np.minimum(a[..., 0], a[..., 1])
    g = np.clip((g - 60) / (200 - 60) * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(g)

boxes = []
os.makedirs(os.path.join(ROOT, "img/pages"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "img/passages"), exist_ok=True)
for f in sorted(glob.glob(hi + "/p-*.png")):
    pg = int(os.path.basename(f)[2:-4])
    page = Image.open(f).convert("RGB")
    a = np.asarray(page).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > 170) & (g > 170) & (b < 150) & ((r + g) / 2 - b > 70)
    m = ndimage.binary_opening(m, iterations=2)
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=12))
    k = 0
    for sl in ndimage.find_objects(lab):
        if m[sl].sum() < 1500:
            continue
        k += 1
        if (pg, k) in FALSE_POSITIVE:
            continue
        ys, xs = sl
        box = dict(page=pg, k=k, x=xs.start, y=ys.start, w=xs.stop - xs.start, h=ys.stop - ys.start)
        boxes.append(box)
        crop = page.crop((max(0, xs.start - PAD), max(0, ys.start - PAD),
                          min(page.width, xs.stop + PAD), min(page.height, ys.stop + PAD)))
        e = enhance(crop)
        s = min(1.6, 1300 / e.width)
        e = e.resize((int(e.width * s), int(e.height * s)), Image.LANCZOS)
        if box["h"] > 2 * box["w"]:  # the vertical margin line on page 2: turn it to read left-to-right
            e = e.rotate(90, expand=True)
        e.save(os.path.join(ROOT, f"img/passages/p{pg:02d}_{k:02d}.jpg"), quality=74)
    sm = page.resize((PAGE_W, round(page.height * PAGE_W / page.width)), Image.LANCZOS)
    sm.save(os.path.join(ROOT, f"img/pages/p{pg:02d}.jpg"), quality=62)
    W, H = page.size

json.dump(dict(dpi=300, page_w=W, page_h=H, boxes=boxes),
          open(os.path.join(ROOT, "results/boxes.json"), "w"), indent=1)
print(len(boxes), "highlighted regions on", pg, "pages")
