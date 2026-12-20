# Tile zoomed crops of selected units: args image units.json out.jpg "line:idx,line:idx,..."
import sys, json
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB')
units = json.load(open(sys.argv[2]))['units']
want = [tuple(int(v) for v in s.split(':')) for s in sys.argv[4].split(',')]
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 20)
tiles = []
for ln, ix in want:
    u = [u for u in units if u['line'] == ln - 1 and u['idx'] == ix][0]
    pad = 12
    c = im.crop((u['x0'] - pad, u['y0'] - pad, u['x1'] + pad, u['y1'] + pad))
    s = 200 / max(c.width, c.height)
    c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))))
    t = Image.new('RGB', (210, 235), 'white'); t.paste(c, (5, 30))
    ImageDraw.Draw(t).text((5, 3), f"{ln}:{ix}", fill=(220, 0, 0), font=font)
    tiles.append(t)
cols = 6; rows = (len(tiles) + cols - 1) // cols
out = Image.new('RGB', (cols * 210, rows * 235), 'white')
for i, t in enumerate(tiles):
    out.paste(t, ((i % cols) * 210, (i // cols) * 235))
out.save(sys.argv[3], quality=90)
