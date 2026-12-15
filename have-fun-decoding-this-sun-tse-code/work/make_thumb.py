#!/usr/bin/env python3
"""Render img/thumb_panel.png: raw digits, the first codes with their letters, and the plaintext."""
import json
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ct = json.load(open(os.path.join(ROOT, "src", "post_arcticshift.json")))["data"][0]["selftext"].strip().split("\n")[-1]

W, H = 1500, 1000
BG, FG, MUTED = (250, 250, 248), (29, 29, 27), (110, 110, 104)
ACC, ACCBG = (11, 110, 79), (227, 243, 236)
BRK, PUN, PAD = (150, 150, 144), (122, 63, 176), (164, 64, 15)

def font(name, size, index=0):
    return ImageFont.truetype(name, size, index=index)

mono = "/System/Library/Fonts/Menlo.ttc"
sans = "/System/Library/Fonts/HelveticaNeue.ttc"
f_title = font(sans, 40, 1)
f_sub = font(sans, 26)
f_dig = font(mono, 21)
f_code = font(mono, 20)
f_let = font(mono, 34, 1)
f_pt = font(mono, 25, 1)
f_small = font(sans, 22)

im = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(im)
x0 = 50
d.text((x0, 34), "“Hello everyone, have fun decoding this!”", font=f_title, fill=FG)
d.text((x0, 86), "u/Damn_carrot · r/cryptograms · June 2024 · 814 digits", font=f_sub, fill=MUTED)

# raw digits (first lines), pads in orange
y = 136
line_len = 104
for li in range(3):
    seg = ct[li * line_len:(li + 1) * line_len]
    x = x0
    for j, ch in enumerate(seg):
        pos = li * line_len + j
        col = PAD if pos == 0 else FG
        d.text((x, y), ch, font=f_dig, fill=col)
        x += d.textlength(ch, font=f_dig)
    y += 30
d.text((x0, y), "…", font=f_dig, fill=MUTED)

# code grid: 16 codes per row, first 64 codes
y = 270
body = ct[1:-1]
pairs = [int(body[i:i + 2]) for i in range(0, len(body), 2)]
cw, ch_ = 84, 86
for r in range(4):
    for c in range(16):
        k = r * 16 + c
        n = pairs[k]
        x = x0 + c * cw
        if n >= 90:
            fill, let, lc = (239, 238, 233), "␣", BRK
        elif n >= 46:
            fill, let, lc = (241, 232, 250), {46: ".", 47: ":", 48: ",", 49: ";"}[n], PUN
        else:
            fill, let, lc = ACCBG, chr(65 + n - 20), ACC
        d.rounded_rectangle((x, y, x + cw - 8, y + ch_ - 10), radius=8, fill=fill, outline=(220, 220, 212))
        code = f"{n:02d}"
        tw = d.textlength(code, font=f_code)
        d.text((x + (cw - 8 - tw) / 2, y + 6), code, font=f_code, fill=MUTED)
        lw = d.textlength(let, font=f_let)
        d.text((x + (cw - 8 - lw) / 2, y + 30), let, font=f_let, fill=lc)
    y += ch_

# plaintext
y += 18
d.text((x0, y), "A=20 … Z=45 · 46–49 = . : , ; · 90–99 = word break · one pad digit at each end", font=f_small, fill=MUTED)
y += 44
pt = ("SUN-TSE DIT : LES TROUPES SONT LA GRANDE AFFAIRE D'UN ETAT ; C'EST D'ELLES QUE DEPENDENT "
      "LA VIE OU MORT DES SUJETS, L'AGRANDISSEMENT OU LA DECADENCE DE L'EMPIRE : NE PAS FAIRE DE "
      "SERIEUSES REFLEXIONS SUR CE QUI LES CONCERNE …")
for line in textwrap.wrap(pt, 88):
    d.text((x0, y), line, font=f_pt, fill=FG)
    y += 36
y += 10
d.text((x0, y), "Sun Tzu, Art of War, Article I, in Amiot’s 1772 French translation", font=f_sub, fill=ACC)

os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
im.save(os.path.join(ROOT, "img", "thumb_panel.png"))
print("saved img/thumb_panel.png", im.size, "content bottom y =", y + 34)
