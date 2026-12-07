"""Crop a region of the scan given in DISPLAY coordinates (1624-wide view) and upscale.
usage: zoom.py x0 y0 x1 y1 out.png [scale]"""
import sys
from PIL import Image, ImageDraw
src = '/Users/doranchak/projects/github/misc-crypto-mysteries/sumerian-cult-birthday-letter/images/original.png'
im = Image.open(src)
s = im.width / 1624
x0, y0, x1, y1 = [int(float(v) * s) for v in sys.argv[1:5]]
sc = float(sys.argv[6]) if len(sys.argv) > 6 else 2.5
cr = im.crop((x0, y0, x1, y1))
cr = cr.resize((int(cr.width * sc), int(cr.height * sc)), Image.LANCZOS)
ImageDraw.Draw(cr).rectangle((0, 0, 8, 8), fill='red')
cr.save(sys.argv[5])
