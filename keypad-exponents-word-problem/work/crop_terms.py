"""Cut the handwritten terms out of the Reddit photo for the report.

Usage: /opt/homebrew/bin/python3.11 -I work/crop_terms.py <report folder>
Boxes are pixels in src/heniklkx83r61.jpg (1620x2880).
"""
import sys
from pathlib import Path
from PIL import Image

root = Path(sys.argv[1])
im = Image.open(root / "src" / "heniklkx83r61.jpg").convert("RGB")

# (name, box) -- one box per base^exponent term, plus the whole block
TERMS = [
    ("t1_4e3", (330, 1190, 450, 1335)),
    ("t2_5e3", (395, 1300, 500, 1415)),
    ("t3_4e3", (552, 1325, 655, 1425)),
    ("t4_5e2", (705, 1305, 830, 1420)),
    ("t5_3e2", (893, 1335, 1010, 1430)),
    ("t6_9e3", (390, 1430, 470, 1530)),
    ("t7_6e3", (545, 1425, 630, 1525)),
    ("t8_8e2", (692, 1430, 790, 1525)),
]
for name, box in TERMS:
    c = im.crop(box)
    c.save(root / "img" / f"{name}.jpg", quality=90)

im.crop((300, 1150, 1480, 1580)).save(root / "img" / "equations.jpg", quality=90)
c = im.crop((700, 1290, 1000, 1450))
c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save(root / "img" / "exponent_5_2_zoom.jpg", quality=92)

# contact sheet for checking the boxes
W = sum(Image.open(root / "img" / f"{n}.jpg").width for n, _ in TERMS) + 10 * len(TERMS)
H = max(Image.open(root / "img" / f"{n}.jpg").height for n, _ in TERMS)
sheet = Image.new("RGB", (W, H), "white")
x = 0
for n, _ in TERMS:
    t = Image.open(root / "img" / f"{n}.jpg")
    sheet.paste(t, (x, 0))
    x += t.width + 10
sheet.save(root / "work" / "contact_sheet.png")
print("ok", len(TERMS), "terms")

# glyph comparison for the disputed exponent of the 3rd term on line 2
COMPARE = [
    ("cmp_exp_5", (770, 1316, 836, 1374)),    # the disputed exponent (with the 5's double flag)
    ("cmp_exp_3", (978, 1330, 1022, 1380)),   # exponent of 3^2
    ("cmp_exp_8", (742, 1430, 790, 1482)),    # exponent of 8^2
    ("cmp_8_base", (686, 1442, 750, 1522)),   # base 8 of 8^2
    ("cmp_8_ans", (1268, 1352, 1318, 1428)),  # the 8 in 390823
]
for name, box in COMPARE:
    c = im.crop(box)
    c = c.resize((c.width * 120 // c.height, 120), Image.LANCZOS)
    c.save(root / "img" / f"{name}.jpg", quality=92)
