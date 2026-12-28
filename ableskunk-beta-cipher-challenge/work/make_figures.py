"""Figures: Part II in rows of 18 with the every-18th-letter column highlighted (+ decoded letters)."""
from PIL import Image, ImageDraw, ImageFont
C = open('../src/ciphertext.txt').read().split('II.')[1].strip()
mono = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 30)
small = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 18)
cw, ch, x0, y0 = 34, 40, 70, 70
rows = (len(C) + 17) // 18
W = x0 + 18 * cw + 140; H = y0 + rows * ch + 40
im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
d.text((x0, 18), 'Part II written 18 letters per row', fill='#333', font=small)
for j in range(18): d.text((x0 + j * cw + 8, 46), str(j + 1), fill='#888', font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 13))
d.rectangle([x0 + 17 * cw - 2, y0 - 4, x0 + 18 * cw + 2, y0 + 22 * ch], fill='#ffe08a')
for i, c in enumerate(C):
    r, j = divmod(i, 18)
    d.text((x0 - 55, y0 + r * ch + 6), f'{r*18+1:3d}', fill='#aaa', font=small)
    d.text((x0 + j * cw + 6, y0 + r * ch), c, fill='#b00000' if j == 17 else '#222', font=mono)
    if j == 17:
        p = chr((ord(c) - 65 - 18) % 26 + 65)
        d.text((x0 + 18 * cw + 22, y0 + r * ch), '\u2192 ' + p, fill='#0a5c2b', font=mono)
im.save('../img/part2_grid18.png')
print(im.size)

# Spoiler-free figure (thumbnail): Part II in 14 rows of 29, no highlighting, no decoded letters.
cw2, ch2, x2, y2 = 30, 40, 64, 64
rows2 = len(C) // 29
im2 = Image.new('RGB', (x2 + 29 * cw2 + 30, y2 + rows2 * ch2 + 30), 'white'); d2 = ImageDraw.Draw(im2)
d2.text((x2, 22), 'Part II, 406 letters (14 rows of 29)', fill='#333', font=small)
for i, c in enumerate(C):
    r, j = divmod(i, 29)
    if j == 0: d2.text((x2 - 52, y2 + r * ch2 + 6), f'{i+1:3d}', fill='#aaa', font=small)
    d2.text((x2 + j * cw2 + 4, y2 + r * ch2), c, fill='#222', font=mono)
im2.save('../img/part2_grid_plain.png')
print(im2.size)
