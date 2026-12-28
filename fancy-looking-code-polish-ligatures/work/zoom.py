# zoom.py x0 y0 x1 y1 scale out.png [image] -- crop (source pixel coords), autocontrast, rescale, draw source-coordinate ruler
import sys
from PIL import Image, ImageOps, ImageDraw
x0, y0, x1, y1 = map(int, sys.argv[1:5]); s = float(sys.argv[5]); out = sys.argv[6]
src = sys.argv[7] if len(sys.argv) > 7 else 'src/threads/DSaeBhijVRs_note_3252x1829.webp'
g = ImageOps.grayscale(Image.open(src))
c = ImageOps.autocontrast(g.crop((x0, y0, x1, y1)), cutoff=1).resize((int((x1 - x0) * s), int((y1 - y0) * s)), Image.LANCZOS).convert('RGB')
d = ImageDraw.Draw(c)
step = 10 if s >= 2 else (25 if s >= 0.8 else 50)
big = step * 5 if step != 25 else 100
for x in range((x0 // step + 1) * step, x1, step):
    X = (x - x0) * s; d.line([(X, 0), (X, 6 if x % big else 14)], fill=(255, 0, 0))
    if x % big == 0: d.text((X + 2, 14), str(x), fill=(255, 0, 0))
for y in range((y0 // step + 1) * step, y1, step):
    Y = (y - y0) * s; d.line([(0, Y), (6 if y % big else 14, Y)], fill=(0, 0, 255))
    if y % big == 0: d.text((16, Y - 5), str(y), fill=(0, 0, 255))
c.save(out)
