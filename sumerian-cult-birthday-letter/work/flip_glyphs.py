"""Rotate each glyph of the upside-down passage (line 17, x>=940) by 180 degrees in place,
keeping the original left-to-right order, so it reads like the rest of the letter.
Glyph x-ranges were set by hand from 2.6x zooms (original pixel coordinates)."""
import sys
from PIL import Image, ImageDraw
src = '/Users/doranchak/projects/github/misc-crypto-mysteries/sumerian-cult-birthday-letter/images/original.png'
Y0, Y1 = 2290, 2425
CUTS = [(945, 1015),
        (1068, 1104), (1116, 1168), (1170, 1212), (1212, 1251), (1251, 1291), (1291, 1334),
        (1350, 1394), (1394, 1434),
        (1503, 1549), (1549, 1590), (1608, 1668), (1676, 1712), (1726, 1810),
        (1812, 1851), (1851, 1890),
        (1972, 2012), (2012, 2058), (2076, 2111), (2111, 2160),
        (2176, 2218), (2228, 2268),
        (2342, 2386), (2386, 2421), (2421, 2458), (2458, 2478)]
im = Image.open(src).convert('RGB')
x0, x1 = 930, 2478
strip = im.crop((x0, Y0, x1, Y1))
out = Image.new('RGB', strip.size, (255, 250, 240))
out.paste(strip, (0, 0))
for s, e in CUTS:
    piece = im.crop((s, Y0, e, Y1)).rotate(180)
    out.paste(piece, (s - x0, 0))
if len(sys.argv) > 2:
    sc = float(sys.argv[2])
    out = out.resize((int(out.width * sc), int(out.height * sc)), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    for i, (s, e) in enumerate(CUTS):
        d.text((int((s - x0) * sc) + 2, 2), str(i), fill='blue')
out.save(sys.argv[1])
