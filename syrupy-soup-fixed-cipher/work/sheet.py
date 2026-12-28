# Build a labelled comparison sheet from original-pixel boxes: label=x0,y0,x1,y1;...
from PIL import Image, ImageDraw, ImageFont
import sys
im = Image.open(sys.argv[1]); out = sys.argv[2]; scale = float(sys.argv[3])
items = [a.split('=') for a in sys.argv[4:]]
tiles = []
for lab, box in items:
    b = tuple(int(v) for v in box.split(','))
    c = im.crop(b); c = c.resize((int(c.width*scale), int(c.height*scale)))
    tiles.append((lab, c))
W = sum(t.width for _,t in tiles) + 15*len(tiles); H = max(t.height for _,t in tiles) + 30
o = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(o)
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 20)
x = 0
for lab, t in tiles:
    o.paste(t, (x, 30)); d.text((x+3, 3), lab, fill='red', font=f); x += t.width + 15
o.save(out); print(o.size)
