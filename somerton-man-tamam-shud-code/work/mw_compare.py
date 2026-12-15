"""Side-by-side crops of every M/W-like glyph -> ../img/mw_compare.png"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(HERE, '..', 'img', 'SomertonManCode_commons.jpg')).convert('L')
crops = [((40, 60, 230, 310), 'line 1 initial (M/W)'), ((40, 290, 190, 430), 'line 2 initial (struck)'),
         ((60, 420, 200, 610), 'line 3 initial (M/W/N)'), ((20, 820, 200, 1030), 'line 4 M (clear)'),
         ((440, 1030, 650, 1290), 'line 5 M (TTMT)'), ((1020, 990, 1200, 1190), 'line 5 M (SAM)')]
pad, lab = 12, 26
W = sum(c[2] - c[0] for c, _ in crops) + pad * (len(crops) + 1)
H = max(c[3] - c[1] for c, _ in crops) + lab + 2 * pad
out = Image.new('L', (W, H), 255)
d = ImageDraw.Draw(out)
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15)
except OSError:
    font = ImageFont.load_default()
x = pad
for c, t in crops:
    out.paste(im.crop(c), (x, pad))
    d.text((x, H - lab), t, fill=0, font=font)
    x += c[2] - c[0] + pad
out.save(os.path.join(HERE, '..', 'img', 'mw_compare.png'))
print(out.size)
