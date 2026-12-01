import json, sys
from PIL import Image, ImageDraw, ImageFont
S = 3
im = Image.open('../original.jpg').convert('RGB')
big = im.resize((im.width * S, im.height * S), Image.LANCZOS)
d = ImageDraw.Draw(big)
try: f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 20)
except Exception: f = ImageFont.load_default()
G = json.load(open('glyphs.json'))
cols = [(220, 30, 30), (30, 120, 220)]
for k, g in enumerate(G):
    x0, y0, x1, y1 = [v * S for v in g['box']]
    c = cols[(g['i']) % 2]
    d.rectangle([x0, y0, x1, y1], outline=c, width=2)
    d.text((x0 + 2, y1 - 2), g['tok'], fill=c, font=f)
big.save(sys.argv[1] if len(sys.argv) > 1 else 'overlay_check.png')
