"""Draw slot lines and read digits on top of each source image -> img/overlay_*.png

Run: /opt/homebrew/bin/python3.11 -I work/overlays.py
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modl import ROOT, transcription  # noqa: E402

CX = CY = 599.5
t = transcription()
font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 26)
small = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 18)
COL = [(46, 125, 50), (25, 103, 210), (230, 120, 0), (200, 30, 60)]   # digit 0..3
INK = (13, 36, 53)


def pt(a, r):
    return CX + math.cos(math.radians(a)) * r, CY + math.sin(math.radians(a)) * r


def label(d, a, r, text, col, f=font):
    x, y = pt(a, r)
    bb = d.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.rounded_rectangle([x - w / 2 - 6, y - h / 2 - 6, x + w / 2 + 6, y + h / 2 + 8], 6, fill=(255, 255, 255), outline=col, width=2)
    d.text((x - w / 2, y - h / 2 - 3), text, fill=col, font=f)


def base(name):
    im = Image.open(os.path.join(ROOT, "src", name)).convert("RGB")
    # lighten the ink so labels stand out
    px = im.load()
    for yy in range(im.height):
        for xx in range(im.width):
            if px[xx, yy][0] < 128:
                px[xx, yy] = (120, 140, 156)
    return im


def star(key, src, out):
    im = base(src); d = ImageDraw.Draw(im)
    for v in t[key]["vertices"]:
        a, r = v["angle"], v["radius"]
        d.line([(CX, CY), pt(a, r)], fill=(200, 200, 200), width=1)
        if v.get("marker"):
            label(d, a, r + 40 if r < 540 else r - 40, "M", (90, 90, 90), small)
        else:
            label(d, a, r + 32, str(v["level"]), COL[v["level"]])
    d.text((20, 18), "start: East, clockwise", fill=(60, 60, 60), font=small)
    im.save(os.path.join(ROOT, "img", out))


def slots(key, src, out, rlabel, step, first_center):
    im = base(src); d = ImageDraw.Draw(im)
    for e, s in enumerate(t[key]["slots"]):
        a = first_center + e * step
        a0 = a - step / 2
        d.line([pt(a0, 60), pt(a0, 590)], fill=(200, 200, 200), width=1)
        lv = s["level"]
        r = rlabel(a) if callable(rlabel) else rlabel
        label(d, a, r, str(lv), COL[lv], small)
    label(d, first_center, 120, "slot 0", (60, 60, 60), small)
    im.save(os.path.join(ROOT, "img", out))


star("challenge", "challenge_zo0c8aagh18i1.png", "overlay_challenge.png")
star("gallery2_star", "gallery2_star_t0c2bvc0128i1.png", "overlay_gallery2_star.png")
slots("gallery3_ring", "gallery3_ring_iu9piyd0128i1.png", "overlay_gallery3_ring.png", 380, 360 / 28, 180 / 28)
slots("gallery1_triangle", "gallery1_triangle_13wwx5b0128i1.png", "overlay_gallery1_triangle.png", 175, 360 / 28, 180 / 28)
slots("gallery4_blob", "gallery4_blob_yxjyqze0128i1.png", "overlay_gallery4_blob.png", 520, 360 / 28, 180 / 28)
# spiral: segment e spans 10e..10e+10 deg; label just outside the spiral (r ~ 157 + 1.08*a)
slots("gallery5_spiral", "gallery5_spiral_61byhzf0128i1.png", "overlay_gallery5_spiral.png", lambda a: 190 + 1.07 * a, 10, 5)
print(sorted(os.listdir(os.path.join(ROOT, "img"))))
