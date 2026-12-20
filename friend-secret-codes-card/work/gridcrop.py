import sys
from PIL import Image, ImageDraw, ImageFont
src, out, x0, y0, x1, y1 = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
step = int(sys.argv[7]) if len(sys.argv) > 7 else 50
im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
d = ImageDraw.Draw(im)
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 14)
for x in range((x0//step+1)*step, x1, step):
    d.line([(x-x0, 0), (x-x0, y1-y0)], fill=(255, 0, 0) if x % (step*2) == 0 else (255,160,160), width=1)
    if x % (step*2) == 0: d.text((x-x0+2, 2), str(x), fill=(255,0,0), font=f)
for y in range((y0//step+1)*step, y1, step):
    d.line([(0, y-y0), (x1-x0, y-y0)], fill=(0, 0, 255) if y % (step*2) == 0 else (160,160,255), width=1)
    if y % (step*2) == 0: d.text((2, y-y0+2), str(y), fill=(0,0,255), font=f)
im.save(out, quality=90)
