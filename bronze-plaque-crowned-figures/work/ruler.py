"""Make enlarged crops with pixel rulers (original-image coordinates) to locate glyph boxes."""
import sys
from PIL import Image, ImageOps, ImageDraw
src, out, x0, y0, x1, y1, s = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]), float(sys.argv[7])
im = Image.open(src).convert('L')
c = ImageOps.autocontrast(im.crop((x0, y0, x1, y1)), cutoff=1).resize((int((x1-x0)*s), int((y1-y0)*s)), Image.LANCZOS).convert('RGB')
W, H = c.size
canvas = Image.new('RGB', (W, H + 30), 'white')
canvas.paste(c, (0, 30))
d = ImageDraw.Draw(canvas)
step = 20
for x in range((x0 // step) * step, x1, step):
    px = int((x - x0) * s)
    if px < 0: continue
    big = x % 100 == 0
    d.line([(px, 30 if not big else 14), (px, 30)], fill='red' if big else 'black', width=2 if big else 1)
    if big:
        d.text((px + 2, 0), str(x), fill='red')
        d.line([(px, 30), (px, H + 30)], fill=(255, 0, 0), width=1)
canvas.save(out)
