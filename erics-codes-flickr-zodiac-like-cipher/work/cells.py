"""Cut individual cells (row r, col c; 1-based) from the page and tile them, enlarged, with labels.
usage: cells.py page.jpg grid.json out.png r,c r,c ..."""
import sys, json
from PIL import Image, ImageDraw, ImageFont
src, gridf, out = sys.argv[1:4]
cells = [tuple(map(int, s.split(','))) for s in sys.argv[4:]]
im = Image.open(src).convert('RGB')
G = json.load(open(gridf))
bands, cols = G['bands'], G['cols']
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 20)
W, H = 150, 140
per = 10
rows = (len(cells) + per - 1) // per
sheet = Image.new('RGB', (W * min(per, len(cells)), (H + 24) * rows), 'white')
d = ImageDraw.Draw(sheet)
for k, (r, c) in enumerate(cells):
    y0, y1 = bands[r - 1]; yc = (y0 + y1) // 2
    xc = cols[c - 1]
    cell = im.crop((xc - 62, yc - 58, xc + 62, yc + 58)).resize((W - 6, H - 6))
    x = (k % per) * W; y = (k // per) * (H + 24)
    sheet.paste(cell, (x + 3, y + 24))
    d.text((x + 4, y + 2), 'R%dC%d' % (r, c), fill=(0, 100, 0), font=f)
sheet.save(out)
