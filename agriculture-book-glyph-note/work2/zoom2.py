import json, sys, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
boxes = json.load(open(HERE + '/results2/boxes2.json'))
im = Image.open(HERE + '/images/photo2.png').convert('RGB')
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15)
tiles = []
for r in sys.argv[2:]:
    ln, i = r.split(':'); g = boxes[ln][int(i) - 1]
    c = im.crop((g[0] - 8, g[1] - 8, g[2] + 8, g[3] + 8)); s = 110 / c.height
    c = c.resize((int(c.width * s), 110))
    t = Image.new('RGB', (max(c.width, 60), 130), 'white'); t.paste(c, (0, 20)); ImageDraw.Draw(t).text((2, 1), r, fill='red', font=font)
    tiles.append(t)
W = sum(t.width + 8 for t in tiles); out = Image.new('RGB', (W, 130), 'white'); x = 0
for t in tiles: out.paste(t, (x, 0)); x += t.width + 8
out.save(sys.argv[1])
