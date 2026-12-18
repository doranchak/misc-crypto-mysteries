"""Render PNGs of the decoded bitmap and a composite (number + bitmap) image."""
import os, textwrap
from PIL import Image, ImageDraw, ImageFont
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(root, *p)

def load(name):
    return [l.strip() for l in open(R('results', name)) if l.strip()]

def draw(rows, cell, fg=(20, 20, 20), bg=(250, 250, 246), grid=(225, 225, 218)):
    h, w = len(rows), len(rows[0])
    im = Image.new('RGB', (w * cell + 1, h * cell + 1), bg)
    d = ImageDraw.Draw(im)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            box = [x * cell, y * cell, (x + 1) * cell, (y + 1) * cell]
            d.rectangle(box, fill=fg if ch == '#' else bg, outline=grid)
    return im

normal = load('bitmap.txt')
draw(normal, 10).save(R('results', 'bitmap.png'))
draw(load('bitmap_tupper_axes.txt'), 10).save(R('results', 'bitmap_tupper_axes.png'))

# composite: the posted number on top, the decoded picture below
k = open(R('src', 'number.txt')).read().split()[0]
font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 34)
cw = font.getlength('0')
lines = textwrap.wrap(k, int(1061 // cw))
pic = draw(normal, 10)
W = pic.width + 40
lh = 42
H = 20 + lh * len(lines) + 30 + pic.height + 20
im = Image.new('RGB', (W, H), (250, 250, 246))
d = ImageDraw.Draw(im)
for i, l in enumerate(lines):
    d.text((20, 20 + i * lh), l, font=font, fill=(30, 30, 30))
y0 = 20 + lh * len(lines) + 30
d.line([(20, y0 - 15), (W - 20, y0 - 15)], fill=(180, 180, 170), width=2)
im.paste(pic, (20, y0))
im.save(R('results', 'number_and_bitmap.png'))
print(im.size, 'picture at', (20, y0), pic.size)
