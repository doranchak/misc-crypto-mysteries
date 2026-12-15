#!/usr/bin/env python3
"""Interlinear panel of Dopy's letter (cipher above, plaintext below) -> ../img/thumb_panel.png
Run from this folder with a Python that has Pillow."""
import re
from PIL import Image, ImageDraw, ImageFont

from calabar_code import LETTER, decode

W, H = 1500, 1000
MONO = "/System/Library/Fonts/Menlo.ttc"
SANS = "/System/Library/Fonts/HelveticaNeue.ttc"
f_title = ImageFont.truetype(SANS, 46, index=1)
f_sub = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 27)
f_c = ImageFont.truetype(MONO, 34)
f_p = ImageFont.truetype(SANS, 34, index=1)

BLUE, ORANGE, INK, GREY = (37, 125, 224), (230, 98, 30), (25, 25, 25), (110, 110, 110)

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
d.text((50, 36), "Calabar “spoken code” letter, decoded", font=f_title, fill=INK)
d.text((50, 98), "Waliya (2017): vowels A E I O U → 1 2 3 4 5, every consonant + “a”  (Cipher Mysteries, 12 Dec 2017)",
       font=f_sub, fill=GREY)

words = re.findall(r"[0-9A-Za-z]+[,.?!]?|!", LETTER)
x, y = 50, 175
gap, lh = 26, 150
for w in words:
    core = re.sub(r"[^0-9A-Za-z]", "", w)
    punct = w[len(core):]
    plain = decode(core)[0] if core else ""
    cw = d.textlength(core + punct, font=f_c)
    pw = d.textlength(plain.upper() + punct, font=f_p)
    bw = max(cw, pw)
    if x + bw > W - 50:
        x, y = 50, y + lh
    # cipher, coloured by unit
    cx = x + (bw - cw) / 2
    for unit in re.findall(r"[1-6]|[A-Za-z]a|.", core + punct):
        col = ORANGE if unit.isdigit() else (BLUE if len(unit) == 2 else INK)
        d.text((cx, y), unit, font=f_c, fill=col)
        cx += d.textlength(unit, font=f_c)
    px = x + (bw - pw) / 2
    d.text((px, y + 52), plain.upper() + punct, font=f_p, fill=INK)
    x += bw + gap

# the printed original underneath (crop of the paper, p. 123, rendered at 220 dpi)
try:
    src = Image.open("../img/paper_p123_letter.png")
    band = src.crop((0, 270, src.width, 450))
    sc = (W - 100) / band.width
    band = band.resize((int(band.width * sc), int(band.height * sc)))
    d.text((50, 640), "as printed in the paper (p. 123):", font=f_sub, fill=GREY)
    img.paste(band, (50, 685))
    d.rectangle((50, 685, 50 + band.width, 685 + band.height), outline=(200, 200, 200))
except FileNotFoundError:
    pass
d.text((50, H - 60), "orange = vowel digits, blue = consonant + a;  “5” = U (you), “3” = I",
       font=f_sub, fill=GREY)
img.save("../img/thumb_panel.png")
print("wrote ../img/thumb_panel.png", img.size)
