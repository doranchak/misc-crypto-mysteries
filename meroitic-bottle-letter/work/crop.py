import sys
from PIL import Image, ImageOps, ImageDraw
# usage: crop.py page x0 y0 x1 y1 out [scale]
p, x0, y0, x1, y1, out = sys.argv[1:7]
sc = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
im = ImageOps.exif_transpose(Image.open(f'images/page{p}.jpg'))
c = im.crop((int(x0), int(y0), int(x1), int(y1)))
if sc != 1.0:
    c = c.resize((int(c.width*sc), int(c.height*sc)), Image.LANCZOS)
d = ImageDraw.Draw(c); d.rectangle((0,0,12,12), fill=(255,0,0))
c.save(out, quality=90)
print(c.size)
