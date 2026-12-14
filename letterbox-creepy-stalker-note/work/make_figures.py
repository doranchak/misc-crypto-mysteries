#!/usr/bin/env python3
"""Make report figures from img/5JyEr5H.jpg (the hex note).
Run from the folder root: python3.11 -I work/make_figures.py"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

S = 2560 / 2212  # display->original scale used while reading the photo
im = Image.open("img/5JyEr5H.jpg").convert("RGB")
box = tuple(int(v * S) for v in (250, 480, 1950, 1420))
crop = im.crop(box)
crop.save("img/note_crop.jpg", quality=90)

# red-ink isolation (helps with the faded third row)
a = np.asarray(crop).astype(float)
red = np.clip((a[..., 0] - (a[..., 1] + a[..., 2]) / 2) * 3.2, 0, 255)
Image.fromarray((255 - red).astype("uint8")).save("img/note_redink.png")

# annotated overlay: hex pair -> ASCII -> +1
rows = [["53", "48", "4d", "58", "54"], ["51", "4b", "2e", "42", "4e"],
        ["4c", "2f", "4d", "47", "4b"], ["35", "4a", "33", "30"]]
ys = [630, 830, 1035, 1240]                 # display coords of the row centres
xs = [440, 780, 1080, 1390, 1700]           # display coords of the pair centres
ov = crop.copy()
d = ImageDraw.Draw(ov, "RGBA")
try:
    f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 62)
    f2 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 44)
    f3 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 30)
except OSError:
    f = f2 = ImageFont.load_default()

def shift(c):
    return chr((ord(c) - 65 + 1) % 26 + 65) if c.isalpha() else c

for r, row in enumerate(rows):
    for c, h in enumerate(row):
        x = int(xs[c] * S) - box[0]
        y = int(ys[r] * S) - box[1] + 82
        ch = chr(int(h, 16))
        label = "%s \u2192 %s" % (ch, shift(ch))
        w = d.textlength(label, font=f2)
        d.rounded_rectangle((x - w / 2 - 10, y - 6, x + w / 2 + 10, y + 52), 10, fill=(20, 40, 90, 215))
        d.text((x - w / 2, y), label, font=f2, fill=(255, 255, 255, 255))
ov.save("img/note_annotated.jpg", quality=88)
print("crop box", box, "size", crop.size)

# the disputed cell (row 3, pair 5) next to the undisputed "4b" (row 2, pair 2)
full = np.asarray(im).astype(float)
redf = 255 - np.clip((full[..., 0] - (full[..., 1] + full[..., 2]) / 2) * 3.2, 0, 255)
redimg = Image.fromarray(redf.astype("uint8"))
cells = [((640, 770, 900, 910), "row 2, pair 2: 4b"), ((1580, 970, 1840, 1110), "row 3, pair 5: 4b (or 46?)")]
tiles = []
for (x0, y0, x1, y1), cap in cells:
    t = redimg.crop(tuple(int(v * S) for v in (x0, y0, x1, y1))).resize((520, 280), Image.LANCZOS).convert("RGB")
    canvas = Image.new("RGB", (520, 330), "white")
    canvas.paste(t, (0, 0))
    ImageDraw.Draw(canvas).text((10, 290), cap, font=f3, fill=(0, 0, 0))
    tiles.append(canvas)
cmp_img = Image.new("RGB", (1060, 330), "white")
cmp_img.paste(tiles[0], (0, 0)); cmp_img.paste(tiles[1], (540, 0))
cmp_img.save("img/cell_4b_compare.png")
