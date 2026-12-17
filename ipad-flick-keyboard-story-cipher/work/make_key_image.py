#!/usr/bin/env python3
"""Draw img/ipad_flick_key.png: the iPad keyboard with each key's flick symbol,
plus the first words of the ciphertext and their decoding (README thumbnail).

    /opt/homebrew/bin/python3.11 -I work/make_key_image.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "img", "ipad_flick_key.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

ROWS = [("qwertyuiop", "1234567890"), ("asdfghjkl", "@#$&*()'\""), ("zxcvbnm", "%-+=/;:")]
UNUSED = set("jx")
W, H = 1200, 800
BG, PANEL, KEY, LET, SYM, ACC = (250, 250, 248), (226, 227, 231), (255, 255, 255), (29, 29, 27), (120, 120, 128), (11, 110, 79)

SANS = "/System/Library/Fonts/Helvetica.ttc"
MONO = "/System/Library/Fonts/Menlo.ttc"
f_let = ImageFont.truetype(SANS, 46)
f_sym = ImageFont.truetype(MONO, 34)
f_ct = ImageFont.truetype(MONO, 40)
f_pt = ImageFont.truetype(MONO, 40)

im = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(im)
kw, gap = 98, 10
left0 = (W - (10 * kw + 9 * gap)) // 2
top = 60
d.rounded_rectangle((left0 - 18, top - 18, left0 + 10 * kw + 9 * gap + 18, top + 3 * (kw + gap) - gap + 18), 22, fill=PANEL)
for r, (ls, ss) in enumerate(ROWS):
    x = left0 + [0, kw // 2, kw + kw // 2][r]
    y = top + r * (kw + gap)
    for l, s in zip(ls, ss):
        alpha = l in UNUSED
        d.rounded_rectangle((x, y, x + kw, y + kw), 12, fill=(240, 240, 242) if alpha else KEY)
        sc = (190, 190, 196) if alpha else ACC
        lc = (180, 180, 186) if alpha else LET
        d.text((x + kw / 2, y + 28), s, font=f_sym, fill=sc, anchor="mm")
        d.text((x + kw / 2, y + 70), l, font=f_let, fill=lc, anchor="mm")
        x += kw + gap

ct = "8 “99’ @5 :6 363 8; 5(3 :84494."
pt = "i look at my eye in the mirror."
cw = f_ct.getlength("M")
x0 = (W - cw * len(ct)) / 2
y_ct, y_pt = 520, 590
for i, (a, b) in enumerate(zip(ct, pt)):
    cx = x0 + i * cw + cw / 2
    d.text((cx, y_ct), a, font=f_ct, fill=ACC if a != " " else LET, anchor="mm")
    d.text((cx, y_pt), b, font=f_pt, fill=LET, anchor="mm")
d.text((W / 2, 690), "swipe down on a key to type its symbol", font=ImageFont.truetype(SANS, 34), fill=SYM, anchor="mm")
im.save(OUT)
print(OUT, im.size)
