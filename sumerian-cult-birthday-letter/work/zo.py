"""Crop region in ORIGINAL pixel coordinates and upscale. usage: zo.py x0 y0 x1 y1 out [scale]"""
import sys
from PIL import Image, ImageDraw
im = Image.open('/Users/doranchak/projects/github/misc-crypto-mysteries/sumerian-cult-birthday-letter/images/original.png')
x0, y0, x1, y1 = [int(v) for v in sys.argv[1:5]]
sc = float(sys.argv[6]) if len(sys.argv) > 6 else 3
cr = im.crop((x0, y0, x1, y1))
cr = cr.resize((int(cr.width * sc), int(cr.height * sc)), Image.LANCZOS)
d = ImageDraw.Draw(cr)
d.rectangle((0, 0, 8, 8), fill='red')
# tick marks every 50 original px along top
for x in range((x0 // 50 + 1) * 50, x1, 50):
    X = int((x - x0) * sc); d.line((X, 0, X, 12), fill='blue', width=2); d.text((X + 2, 0), str(x), fill='blue')
cr.save(sys.argv[5])
