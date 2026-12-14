"""Pixel-level analysis of the r/codes 1yj1yk4 image (u7j60452847i1.jpeg).

Writes brightened / level-sliced views to img/ and a text summary to
results/pixel_levels.txt.  Run with /opt/homebrew/bin/python3.11 (numpy+PIL).
"""
import os, sys, hashlib
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "img", "u7j60452847i1.jpeg")
IMG = os.path.join(ROOT, "img")
RES = os.path.join(ROOT, "results")

raw = open(SRC, "rb").read()
im = np.array(Image.open(SRC).convert("RGB")).astype(int)
g = im.mean(2)
H, W = g.shape
out = []
out.append(f"file {os.path.basename(SRC)}  {len(raw)} bytes  md5 {hashlib.md5(raw).hexdigest()}")
out.append(f"size {W}x{H}, mode RGB (baseline JPEG)")
# trailing data after EOI?
eoi = raw.rfind(b"\xff\xd9")
out.append(f"EOI marker at byte {eoi}; bytes after EOI: {len(raw) - eoi - 2}")
# APP / COM segments
i, segs = 2, []
while i < len(raw) - 4 and raw[i] == 0xFF:
    m = raw[i + 1]
    if m == 0xDA:
        break
    L = int.from_bytes(raw[i + 2:i + 4], "big")
    segs.append(f"FF{m:02X}({L})")
    i += 2 + L
out.append("segments before scan: " + " ".join(segs))
out.append(f"max |R-G|={np.abs(im[...,0]-im[...,1]).max()}  max |G-B|={np.abs(im[...,1]-im[...,2]).max()}  (greyscale image)")

# histogram of the grey level (rounded)
gi = np.rint(g).astype(int)
hist = np.bincount(gi.ravel(), minlength=256)
out.append("grey-level histogram 0..20: " + " ".join(f"{v}:{hist[v]}" for v in range(21)))
out.append(f"pixels >= 128: {int((gi >= 128).sum())}")

# where are the mid-dark pixels (5..20)?  -> bounding box of the text block
mask = (gi >= 5) & (gi <= 20)
ys, xs = np.nonzero(mask)
# ignore the logo area (top half) -- only rows below 600
sel = ys > 600
out.append(f"pixels with level 5..20 below row 600: {int(sel.sum())}, bbox x {xs[sel].min()}-{xs[sel].max()}, y {ys[sel].min()}-{ys[sel].max()}")
core = gi[(gi >= 6) & (gi <= 16)]
out.append(f"text core level: median {np.median(core):.0f} (out of 255) = {np.median(core)/255*100:.1f}% brightness")

# rows profile -> text line positions
rowsum = mask[600:].sum(1)
lines, inrun = [], False
for y, v in enumerate(rowsum):
    if v > 20 and not inrun:
        start, inrun = y, True
    elif v <= 20 and inrun:
        lines.append((start + 600, y + 600)); inrun = False
out.append("text line bands (y0,y1): " + ", ".join(f"{a}-{b}" for a, b in lines))

# anything else dark-but-not-black outside text + logo?
other = (gi >= 3) & (gi <= 40)
other[600:900, 230:850] = False      # text block
other[100:470, 340:740] = False      # logo
out.append(f"level 3..40 pixels outside text/logo areas: {int(other.sum())}")

# LSB planes: fraction of ones per channel in the black background
bg = gi == 0
for c, nm in enumerate("RGB"):
    lsb = im[..., c] & 1
    out.append(f"LSB {nm}: ones overall {lsb.mean():.4f}, ones in pure-black area {lsb[bg].mean():.4f}")

open(os.path.join(RES, "pixel_levels.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))

# --- views ---
def save(arr, name):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(os.path.join(IMG, name))

save(g * 20, "bright_x20.png")                         # simple gain
gam = 255 * (g / 255) ** 0.25
save(gam, "gamma_025.png")
# level-sliced false colour: 0 black, 1-4 dark blue (JPEG noise), 5-20 yellow (text), >20 white
fc = np.zeros((H, W, 3), np.uint8)
fc[(gi >= 1) & (gi <= 4)] = (40, 60, 140)
fc[(gi >= 5) & (gi <= 20)] = (255, 205, 40)
fc[gi > 20] = (255, 255, 255)
Image.fromarray(fc).save(os.path.join(IMG, "level_slice.png"))
# LSB view of green channel
save((im[..., 1] & 1) * 255, "lsb_green.png")
# text crop, brightened
y0, y1 = lines[0][0] - 25, lines[-1][1] + 25
x0, x1 = xs[sel].min() - 25, xs[sel].max() + 25
save((g * 20)[y0:y1, x0:x1], "text_crop.png")
print("crop", x0, y0, x1, y1)
