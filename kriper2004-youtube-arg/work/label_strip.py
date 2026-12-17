"""Stack the top-left label crops of a range of 10-fps frames into one image."""
import sys, os
from PIL import Image, ImageDraw
d, a, b, step, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
box = tuple(int(x) for x in (sys.argv[6].split(',') if len(sys.argv) > 6 else '0,0,370,48'.split(',')))
crops = []
for i in range(a, b + 1, step):
    im = Image.open(os.path.join(d, f'f_{i:05d}.jpg')).crop(box)
    c = Image.new('RGB', (im.width + 70, im.height), 'white')
    c.paste(im, (70, 0))
    ImageDraw.Draw(c).text((2, 2), f'{i/10:.1f}s', fill='black')
    crops.append(c)
W = max(c.width for c in crops); H = sum(c.height for c in crops)
sheet = Image.new('RGB', (W, H), 'white')
y = 0
for c in crops:
    sheet.paste(c, (0, y)); y += c.height
sheet.save(out)
