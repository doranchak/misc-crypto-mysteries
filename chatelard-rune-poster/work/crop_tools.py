#!/usr/bin/env python3
"""Helpers used while transcribing poster_scan.jpg (run with python3 -I from the repo root).

  python3 -I chatelard-rune-poster/work/crop_tools.py profile           # ink-density row profile of the body
  python3 -I chatelard-rune-poster/work/crop_tools.py crop x0 y0 x1 y1 out.png [scale] [mirror]
  python3 -I chatelard-rune-poster/work/crop_tools.py overlay out.png   # draw every region of regions.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(os.path.dirname(HERE), "poster_scan.jpg")


def profile():
    import numpy as np
    a = np.array(Image.open(IMG).convert("L")).astype(float)
    ink = (a[:, 300:1650] < 110).sum(1)
    s = np.convolve(ink, np.ones(9) / 9, "same")
    for y in range(780, 2480, 10):
        print(y, int(s[y]), "#" * int(s[y] // 8))


def crop(x0, y0, x1, y1, out, scale=1.5, mirror=False):
    r = Image.open(IMG).crop((x0, y0, x1, y1))
    if mirror:
        r = ImageOps.mirror(r)
    r = r.resize((int(r.width * scale), int(r.height * scale)), Image.LANCZOS)
    r.save(out)


def overlay(out):
    sys.path.insert(0, HERE)
    from regions import REG
    im = Image.open(IMG).convert("RGB")
    d = ImageDraw.Draw(im)
    for r in REG:
        s = r["s"]
        if s["t"] == "rect":
            d.rectangle((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]), outline=(220, 0, 120), width=3)
        else:
            d.polygon([tuple(p) for p in s["pts"]], outline=(220, 0, 120))
    im.save(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "profile":
        profile()
    elif cmd == "crop":
        x0, y0, x1, y1 = map(int, sys.argv[2:6])
        crop(x0, y0, x1, y1, sys.argv[6], float(sys.argv[7]) if len(sys.argv) > 7 else 1.5,
             len(sys.argv) > 8 and sys.argv[8] == "mirror")
    elif cmd == "overlay":
        overlay(sys.argv[2])
