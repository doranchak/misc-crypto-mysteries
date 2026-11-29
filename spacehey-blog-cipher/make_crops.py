#!/usr/bin/env python3
"""Crop the hint words and the ciphertext from 200-dpi renders of the PDF.

Render first:  pdftoppm -r 200 -png "<pdf>" <render_dir>/page
Then:          python3 make_crops.py <render_dir>
Boxes are PDF points (from pdftotext -bbox); 200 dpi = 200/72 px per pt.
"""
import sys
from PIL import Image

R = 200 / 72
src = sys.argv[1]
p1 = Image.open(f"{src}/page-1.png").convert("RGB")
p2 = Image.open(f"{src}/page-2.png").convert("RGB")

def crop(im, x0, y0, x1, y1):
    return im.crop(tuple(round(v * R) for v in (x0, y0, x1, y1)))

# (name, word box in pt) for the six bold letters; crop a band around each word
# box = from the word before to the word after (x), one text line (y)
HINTS = [
    ("i", (168.9, 164.96, 212.2, 174.98)),        # what [i] can
    ("c", (198.3, 213.7, 260.2, 223.7)),          # fairly a[c]tive on
    ("a", (421.0, 252.7, 517.0, 262.7)),          # involving [a]llegations of
    ("r", (224.2, 330.7, 273.6, 340.7)),          # to othe[r]s, it
    ("u", (305.3, 369.7, 406.3, 379.7)),          # their rep[u]tations tanked
    ("s", (381.0, 467.2, 438.9, 477.2)),          # hard to [s]pot.)
]
for name, (x0, y0, x1, y1) in HINTS:
    crop(p1, x0 - 3, y0 + 0.2, x1 + 3, y1 + 0.6).save(f"images/hint-{name}.png", optimize=True)

# ciphertext as posted: page 1 from the first cipher line to the bottom margin,
# then the two cipher lines and the closing sentence at the top of page 2
a = crop(p1, 140, 492, 598, 753)
b = crop(p2, 140, 27, 598, 70)
out = Image.new("RGB", (a.width, a.height + b.height), "white")
out.paste(a, (0, 0)); out.paste(b, (0, a.height))
out.save("images/ciphertext.png", optimize=True)

# the post header and opening for context
crop(p1, 140, 122, 598, 480).save("images/post-top.png", optimize=True)
# the two comments that give the key
crop(p2, 140, 190, 598, 410).save("images/comments-metalheart.png", optimize=True)
