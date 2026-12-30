#!/usr/bin/env python3
"""Build report images from the photo and the GhostPCL renders.

  img/photo_web.jpg       downsized photo for the page
  img/thumb_src.jpg       upright crop used for the README thumbnail
  img/strip_upright.jpg   the typed line, rotated upright (crop of the original)
  img/ghostpcl_pc8.png    GhostPCL printing the 40 visible bytes as PC-8 Courier text
  img/ghostpcl_page.png   GhostPCL rendering of work/reconstructed.pxl (min-pooled so the
                          1-pixel rule survives downsizing)
  work/glyph_boxes.json   glyph boxes in strip_upright.jpg coordinates

GhostPCL needs its PCL fonts: download NimbusMono-Regular.ttf from
ghostpdl/pcl/urwfonts into a folder and pass it as PCLFONTSOURCE (see ghostpcl_checks.sh).
Run:  python3 -I work/make_images.py <dir with recon.png and pc8text.png>
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, "img")
SRC = os.path.join(IMG, "zj7e57mdqt991.jpg")
renders = sys.argv[1] if len(sys.argv) > 1 else HERE

photo = Image.open(SRC)
w = photo.copy(); w.thumbnail((1400, 1400)); w.save(os.path.join(IMG, "photo_web.jpg"), quality=86)

# README thumbnail source: the photo turned upright, middle of the line with the board above
photo.rotate(-90, expand=True).crop((700, 1080, 2500, 2280)).save(os.path.join(IMG, "thumb_src.jpg"), quality=80)

# upright strip: original x 1500-1800, y 0-3000, rotated clockwise
strip = photo.crop((1500, 0, 1800, 3000)).rotate(-90, expand=True)     # 3000 x 300
Y0, Y1 = 55, 265
strip_c = strip.crop((60, Y0, 3000, Y1))
strip_c.save(os.path.join(IMG, "strip_upright.jpg"), quality=90)

# glyph boxes by connected components on the upright strip
g = np.array(strip.convert("L")).astype(float)
ink = (ndimage.uniform_filter(g, 61) - g) > 40
lab, n = ndimage.label(ink)
boxes = []
for i, s in enumerate(ndimage.find_objects(lab)):
    if (lab[s] == i + 1).sum() < 60: continue
    y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
    if y1 < 60 or y0 > 250: continue
    boxes.append([x0, x1, y0, y1])
boxes.sort()
merged = []
for b in boxes:
    if merged and b[0] < merged[-1][1] - 3:
        m = merged[-1]; merged[-1] = [min(m[0], b[0]), max(m[1], b[1]), min(m[2], b[2]), max(m[3], b[3])]
    else:
        merged.append(b)
# the 13th box is "└☺" touching: split it where the corner's foot meets the smiley
out = []
for b in merged:
    if b[1] - b[0] > 100:
        out.append([b[0], b[0] + 46, b[2], b[2] + 66]); out.append([b[0] + 42, b[1], b[2] + 10, b[3]])
    else:
        out.append(b)
assert len(out) == 40, len(out)
gb = [dict(x=b[0] - 60, y=b[2] - Y0, w=b[1] - b[0], h=b[3] - b[2]) for b in out]
json.dump(dict(width=strip_c.width, height=strip_c.height, boxes=gb),
          open(os.path.join(HERE, "glyph_boxes.json"), "w"), indent=0)

# GhostPCL PC-8 text rendering (300 dpi), cropped to ink
p = os.path.join(renders, "pc8text.png")
if os.path.exists(p):
    a = np.array(Image.open(p).convert("L"))
    ys, xs = np.where(a < 128)
    Image.fromarray(a).crop((xs.min() - 20, ys.min() - 24, xs.max() + 20, ys.max() + 24)).save(
        os.path.join(IMG, "ghostpcl_pc8.png"))

# GhostPCL render of the reconstructed job (600 dpi Letter), min-pooled 10x
p = os.path.join(renders, "recon.png")
if os.path.exists(p):
    a = np.array(Image.open(p).convert("L"))
    H, W = a.shape
    small = a[:H // 10 * 10, :W // 10 * 10].reshape(H // 10, 10, W // 10, 10).min(axis=(1, 3))
    Image.fromarray(small).save(os.path.join(IMG, "ghostpcl_page.png"))
    ys, xs = np.where(a < 128)
    print("render: dark pixels", len(ys), "rows", sorted(set(ys.tolist())), "x", xs.min(), xs.max())
print("glyph boxes:", len(gb), "strip", strip_c.size)
