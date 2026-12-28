import sys, json
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); data = json.load(open(sys.argv[2])); out = sys.argv[3]
d = ImageDraw.Draw(im)
try: f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 11)
except Exception: f = None
cols = [(220,0,0),(0,0,220),(0,140,0)]
for L in data:
    for j, b in enumerate(L['boxes']):
        c = cols[j % 3]
        d.rectangle(b[0:1]+b[2:3]+b[1:2]+b[3:4], outline=c)
        tok = L['tokens'][j] if j < len(L['tokens']) else '?'
        d.text((b[0], b[2]-11), f'{j+1}:{tok}', fill=c, font=f)
im.save(out)
