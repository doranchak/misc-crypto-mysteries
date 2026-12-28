# Render each line's word boxes as a strip of crops (for checking boxes)
import json, sys
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); W = json.load(open(sys.argv[2]))['lines']; outdir = sys.argv[3]
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
for ln, words in W.items():
    tiles = []
    for i, (kind, x0, y0, x1, y1) in enumerate(words):
        c = im.crop((x0, y0, x1, y1)); s = 0.6; c = c.resize((int(c.width*s), int(c.height*s)))
        tiles.append((f'{ln}.{i}', c))
    Wd = sum(t.width for _, t in tiles) + 12*len(tiles); H = max(t.height for _, t in tiles) + 28
    o = Image.new('RGB', (Wd, H), 'white'); d = ImageDraw.Draw(o); x = 0
    for lab, t in tiles:
        o.paste(t, (x, 28)); d.text((x+2, 2), lab, fill='red', font=f); d.rectangle([x, 28, x+t.width-1, 28+t.height-1], outline='blue'); x += t.width + 12
    o.save(f'{outdir}/ws_{ln}.jpg', quality=85)
