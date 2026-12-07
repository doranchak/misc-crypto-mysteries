"""Crop a page region and overlay a coordinate grid (original-pixel coords).
usage: grid.py page x0 y0 x1 y1 out.jpg [scale] [step]"""
import sys
from PIL import Image, ImageOps, ImageDraw
p, x0, y0, x1, y1, out = sys.argv[1:7]
x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
sc = float(sys.argv[7]) if len(sys.argv) > 7 else 0.7
st = int(sys.argv[8]) if len(sys.argv) > 8 else 50
im = ImageOps.exif_transpose(Image.open(f'images/page{p}.jpg')).crop((x0, y0, x1, y1))
im = im.resize((int(im.width * sc), int(im.height * sc)))
d = ImageDraw.Draw(im)
for x in range((x0 // st + 1) * st, x1, st):
    X = (x - x0) * sc
    d.line((X, 0, X, im.height), fill=(0, 120, 255) if x % 100 == 0 else (150, 200, 255), width=1)
    if x % 100 == 0:
        d.text((X + 2, 2), str(x), fill=(200, 0, 0))
for y in range((y0 // st + 1) * st, y1, st):
    Y = (y - y0) * sc
    d.line((0, Y, im.width, Y), fill=(0, 160, 0) if y % 100 == 0 else (160, 230, 160), width=1)
    if y % 100 == 0:
        d.text((2, Y + 2), str(y), fill=(200, 0, 0))
im.save(out)
print(im.size)
