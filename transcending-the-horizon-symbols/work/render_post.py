"""Render the post's glyph text to img/post_text.png (the post is text-only; this is just a picture of it)."""
from PIL import Image, ImageDraw, ImageFont
import textwrap
txt = open('results/ciphertext.txt').read()
title = 'Transcending the Horizon: A Journey in Symbols and Digits'
font = ImageFont.truetype('/Library/Fonts/Arial Unicode.ttf', 26)
tfont = ImageFont.truetype('/Library/Fonts/Arial Unicode.ttf', 30)
lines = []
for para in txt.split('\n'):
    if not para.strip(): lines.append(''); continue
    lines += textwrap.wrap(para, 62) or ['']
W, lh = 1400, 40
H = 90 + lh * len(lines) + 30
im = Image.new('RGB', (W, H), (255, 255, 255))
d = ImageDraw.Draw(im)
d.text((30, 25), title, font=tfont, fill=(28, 28, 28))
y = 90
for l in lines:
    d.text((30, y), l, font=font, fill=(26, 26, 27)); y += lh
im.save('img/post_text.png')
print(im.size, len(lines))
