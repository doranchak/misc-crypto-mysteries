#!/usr/bin/env python3
"""Make the label enhancements shown in ../index.html.

The label is a scrap of gummed cloth (the weave is visible) written on in a
bluish ink.  It has gone brown and has a dark stain over its left half, so
plain brightness/contrast mostly brings up the stain and the weave.  The ink
is bluer than both the cloth and the stain, so the b* axis of CIELAB
(blue <-> yellow) separates it: in b* the brown stain is about as "yellow"
as clean cloth and drops out, while the ink stays dark.

Run from the report folder:
    /opt/homebrew/bin/python3.11 work/enhance.py
Writes img/label-*.png|jpg and img/photo-label-box.jpg.
"""
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "source", "imobiuf2r5pc1.jpg")
IMG = os.path.join(ROOT, "img")

# Label crop in the 3264x2448 original photo.
X0, Y0, W, H = 1000, 820, 1060, 660


def stretch(x, lo_pct=1, hi_pct=99):
    lo, hi = np.percentile(x, lo_pct), np.percentile(x, hi_pct)
    return np.clip((x - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8)


def main():
    im = cv2.imread(SRC)
    crop = im[Y0:Y0 + H, X0:X0 + W]
    cv2.imwrite(os.path.join(IMG, "label-crop.jpg"), crop, [cv2.IMWRITE_JPEG_QUALITY, 92])

    # 1. plain greyscale + CLAHE: what ordinary contrast tools give
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(g)
    cv2.imwrite(os.path.join(IMG, "label-gray-clahe.png"), clahe)

    # 2. CIELAB b* channel, lightly blurred to suppress the cloth weave
    lab = cv2.cvtColor(crop, cv2.COLOR_BGR2LAB).astype(np.float32)
    b = lab[:, :, 2]
    bs = cv2.GaussianBlur(b, (0, 0), 2.5)
    cv2.imwrite(os.path.join(IMG, "label-lab-b.png"), stretch(bs))

    # 3. b* minus a wide-blur background (removes slow colour drift)
    bg = cv2.GaussianBlur(bs, (0, 0), 40)
    cv2.imwrite(os.path.join(IMG, "label-lab-b-local.png"), stretch(bs - bg))

    # 4. where the label sits on the rock
    small = im.copy()
    cv2.rectangle(small, (X0, Y0), (X0 + W, Y0 + H), (40, 200, 255), 10)
    small = cv2.resize(small, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(IMG, "photo-label-box.jpg"), small, [cv2.IMWRITE_JPEG_QUALITY, 85])

    front = cv2.imread(os.path.join(ROOT, "source", "3gjcgtf2r5pc1.jpg"))
    front = cv2.resize(front, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(IMG, "photo-front-small.jpg"), front, [cv2.IMWRITE_JPEG_QUALITY, 85])

    # 5. thumbnail source: colour crop beside its b* version
    loc = cv2.cvtColor(stretch(bs - bg), cv2.COLOR_GRAY2BGR)
    pair = np.hstack([crop, loc])
    cv2.imwrite(os.path.join(IMG, "thumb_src.jpg"), pair, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("wrote", sorted(os.listdir(IMG)))


if __name__ == "__main__":
    main()
