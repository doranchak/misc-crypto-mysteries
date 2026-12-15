#!/usr/bin/env python3
"""Draw img/thumb_panel.png: the Base64 "subreddit" and the four decoding layers.
Needs Pillow:  /opt/homebrew/bin/python3.11 -I work/make_thumb.py
"""
import base64
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
post = json.load(open(os.path.join(ROOT, 'src', 'arcticshift_post_szxzyr.json')))['data'][0]
name = post['selftext'].strip().rsplit('/r/', 1)[1]
l1 = base64.b64decode(name).decode().split()
l2 = [t.translate(str.maketrans('0123456789', '5678901234')) for t in l1]
l3 = [chr(64 + int(t)) for t in l2]
l4 = [chr((ord(c) - 65 - 7) % 26 + 65) for c in l3]

W, H, S = 1200, 800, 2
img = Image.new('RGB', (W * S, H * S), '#ffffff')
d = ImageDraw.Draw(img)


def font(path, size, idx=0):
    try:
        return ImageFont.truetype(path, size * S, index=idx)
    except Exception:
        return ImageFont.load_default()


HEL = '/System/Library/Fonts/Helvetica.ttc'
MEN = '/System/Library/Fonts/Menlo.ttc'
f_title = font(HEL, 36, 1)
f_sub = font(HEL, 20)
f_lab = font(HEL, 17, 1)
f_lab2 = font(HEL, 14)
f_b64 = font(MEN, 19)
f_cell = font(MEN, 24, 1)
f_big = font(MEN, 46, 1)

INK, INK2, GRID = '#191919', '#666666', '#dcdfe4'
BLUE, ORANGE, BG2 = '#257de0', '#f47230', '#f5f6f8'


def text_c(x, y, s, f, fill):
    w = d.textlength(s, font=f)
    d.text((x * S - w / 2, y * S), s, font=f, fill=fill)


d.text((40 * S, 26 * S), '“This is the link”  (r/Cipher, Feb 2022)', font=f_title, fill=INK)
d.text((40 * S, 74 * S), 'u/23022022 posted a link to a “subreddit” whose name is Base64.  '
       'OP hint: “Translate this to ROT18”.', font=f_sub, fill=INK2)

# the URL
d.rounded_rectangle((40 * S, 112 * S, (W - 40) * S, 152 * S), radius=8 * S, fill=BG2, outline=GRID, width=S)
d.text((54 * S, 121 * S), 'reddit.com/r/' + name, font=f_b64, fill=INK)

rows = [('1. Base64', 'gives numbers', l1, INK),
        ('2. ROT18', 'digits +5 mod 10', l2, INK),
        ('3. A1Z26', 'number = letter', l3, ORANGE),
        ('4. Caesar −7', 'shift back 7', l4, BLUE)]
x0, cw, ch = 190, 61, 70
y = 186
for lab, sub, cells, col in rows:
    d.text((40 * S, (y + 10) * S), lab, font=f_lab, fill=INK)
    d.text((40 * S, (y + 32) * S), sub, font=f_lab2, fill=INK2)
    for i, c in enumerate(cells):
        x = x0 + i * cw
        d.rounded_rectangle((x * S, y * S, (x + cw - 6) * S, (y + ch - 8) * S), radius=6 * S,
                            fill='#ffffff', outline=GRID if col == INK else col, width=S * (1 if col == INK else 2))
        text_c(x + (cw - 6) / 2, y + 16, c, f_cell, col)
    y += ch + 22

# result
y += 16
d.text((40 * S, (y + 14) * S), 'Result:', font=f_lab, fill=INK)
d.text((x0 * S, y * S), 'r/cipherbutprivate', font=f_big, fill=BLUE)
d.text((x0 * S, (y + 66) * S), '“CIPHER BUT PRIVATE” = a 2-member subreddit OP had created 6 minutes '
       'before posting.', font=f_sub, fill=INK2)
d.text((x0 * S, (y + 94) * S), 'First solved by u/EZice (deleted comment, recovered from the Wayback '
       'Machine).', font=f_sub, fill=INK2)
d.line((40 * S, (H - 62) * S, (W - 40) * S, (H - 62) * S), fill=GRID, width=S)
d.text((40 * S, (H - 48) * S), 'Later OP hint in the thread: “KljyfwaJpwoly” = “DecryptCipher” shifted +7, '
       'the same Caesar step (and the next subreddit).', font=f_sub, fill=INK2)

img = img.resize((W, H), Image.LANCZOS)
os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
img.save(os.path.join(ROOT, 'img', 'thumb_panel.png'))
print('wrote img/thumb_panel.png', img.size)
