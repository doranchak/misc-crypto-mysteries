import sys
from PIL import Image, ImageOps, ImageDraw
im = Image.open(sys.argv[1]).convert('L')
out = sys.argv[2]
x0,y0,x1,y1 = map(int, sys.argv[3:7]); scale=float(sys.argv[7])
c = im.crop((x0,y0,x1,y1))
c = ImageOps.autocontrast(c, cutoff=1)
c = c.resize((int(c.width*scale), int(c.height*scale)), Image.LANCZOS).convert('RGB')
d = ImageDraw.Draw(c); d.rectangle((0,0,8,8), fill=(255,0,0))
c.save(out)
