#!/usr/bin/env python3
"""Cut the photo crops used by index.html from images/original.png.

Run from this folder:  /opt/homebrew/bin/python3.11 make_crops.py
"""
import cv2
import numpy as np

im = cv2.imread("images/original.png")

def save(name, img, width=None, q=86):
    if width and img.shape[1] > width:
        h = int(img.shape[0] * width / img.shape[1])
        img = cv2.resize(img, (width, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"images/{name}.jpg", img, [cv2.IMWRITE_JPEG_QUALITY, q])

# whole page (downscaled)
save("page", im, width=1400, q=84)

# horizontal quotation + heading (original orientation)
X0, X1 = 520, 2270
for name, (y0, y1, x0, x1) in {
    "quote-1": (1015, 1125, X0, X1),
    "quote-2": (1120, 1240, X0, X1),
    "quote-3": (1235, 1362, X0, X1),
    "heading": (1355, 1472, 530, 2060),
}.items():
    save(name, im[y0:y1, x0:x1], width=1400)

# poem: the two blocks are written sideways; rotate 90 deg CCW so they read left to right
rot = cv2.rotate(im[1560:3560, 1150:2250], cv2.ROTATE_90_COUNTERCLOCKWISE)
rows = {
    "poem1-0": (88, 170), "poem1-1": (168, 250), "poem1-2": (242, 314),
    "poem1-3": (304, 378), "poem1-4": (368, 442), "poem1-5": (432, 548),
    "poem2-0": (596, 672), "poem2-1": (666, 750), "poem2-2": (738, 816),
    "poem2-3": (802, 884), "poem2-4": (868, 964), "poem2-5": (948, 1054),
}
for name, (y0, y1) in rows.items():
    x0 = 110 if name.startswith("poem1") else 20
    save(name, rot[y0:y1, x0:1990], width=1400)

# faint erased lines (left middle of the page): downscale to average out paper grain,
# flatten the background, stretch contrast, then upscale for display
c = im[1590:1790, 520:1350].astype(float).mean(axis=2)
c = cv2.resize(c, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA)
d = c - cv2.GaussianBlur(c, (0, 0), 20)
lo, hi = np.percentile(d, [0.5, 75])
d = np.clip((d - lo) / (hi - lo) * 255, 0, 255).astype("uint8")
save("erased-enhanced", cv2.resize(d, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
print("ok")
