"""Crop the Reddit screenshot (https://i.redd.it/68gpautqcmpg1.jpeg, 1080x2400) to the
phone-screen part (the creator's face below is left out) and write glyph boxes.

usage: /opt/homebrew/bin/python3.11 -I work/make_images.py /path/to/68gpautqcmpg1.jpeg
"""
import json, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
src = Image.open(sys.argv[1]).convert("RGB")
assert src.size == (1080, 2400)

CROP = (60, 350, 1000, 1395)              # green bubble, date stamp, garbled bubble
src.crop(CROP).save(os.path.join(ROOT, "images", "screenshot.jpg"), quality=90)
src.crop((826, 1566, 998, 1602)).resize((344, 72), Image.LANCZOS).save(
    os.path.join(ROOT, "images", "efta_label.png"))

LINES = ["88ñ<Θòæ:Y<", "Θ(zÆHäæ:Zä", "ΘhÆ<y8:Σòñ", "{Ñ9YöÆ=XΘ(", "X:ü=8ÜØ"]
BANDS = [(815, 905), (925, 1030), (1040, 1140), (1141, 1250), (1252, 1330)]
# x runs from a dark-pixel column profile (x 105..700, grey < 100); "zÆ" touch and were
# split at the profile minimum x=256; line 5 is read by eye because the red caption
# "OBVIOUSLY THIS LOOKS" covers its lower half.
XS = [
    [(121, 165), (172, 216), (227, 267), (277, 324), (333, 397), (404, 450), (458, 533), (544, 555), (565, 622), (627, 675)],
    [(120, 184), (192, 211), (214, 256), (256, 340), (351, 405), (415, 460), (465, 541), (552, 562), (572, 626), (631, 676)],
    [(121, 184), (193, 233), (240, 324), (331, 378), (384, 428), (433, 478), (490, 500), (512, 563), (569, 616), (626, 666)],
    [(121, 146), (155, 208), (218, 263), (270, 327), (332, 378), (383, 466), (473, 521), (526, 581), (587, 651), (658, 678)],
    [(120, 171), (182, 192), (205, 245), (256, 304), (312, 356), (367, 421), (432, 495)],
]
W, H = CROP[2] - CROP[0], CROP[3] - CROP[1]
boxes = []
for line, (y0, y1), xs in zip(LINES, BANDS, XS):
    assert len(line) == len(xs), line
    for ch, (x0, x1) in zip(line, xs):
        boxes.append({"ch": ch,
                      "x": round((x0 - 4 - CROP[0]) / W * 100, 2), "y": round((y0 - CROP[1]) / H * 100, 2),
                      "w": round((x1 - x0 + 8) / W * 100, 2), "h": round((y1 - y0) / H * 100, 2)})
json.dump(boxes, open(os.path.join(HERE, "glyph_boxes.json"), "w"), ensure_ascii=False, indent=0)
print(len(boxes), "boxes")
