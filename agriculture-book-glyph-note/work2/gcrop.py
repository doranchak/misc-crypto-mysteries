"""Zoomed crops of glyphs by LINE:INDEX (1-based glyph index in results2/glyphs2.json). usage: gcrop.py OUT.png B6:1 K10:9 ..."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
gl = json.load(open(HERE + '/results2/glyphs2.json')); im = Image.open(HERE + '/images/photo2.png').convert('RGB')
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15); tiles = []
for r in sys.argv[2:]:
    ln, i = r.split(':'); name, b = gl[ln][int(i) - 1]
    c = im.crop((b[0] - 10, b[1] - 10, b[2] + 10, b[3] + 10)); s = 120 / c.height; c = c.resize((int(c.width * s), 120))
    t = Image.new('RGB', (max(c.width, 80), 142), 'white'); t.paste(c, (0, 22)); ImageDraw.Draw(t).text((2, 2), f'{r} {name}', fill='red', font=font); tiles.append(t)
out = Image.new('RGB', (sum(t.width + 8 for t in tiles), 142), 'white'); x = 0
for t in tiles: out.paste(t, (x, 0)); x += t.width + 8
out.save(sys.argv[1])
