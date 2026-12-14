"""Draw transcription boxes + readings over the scan (for checking).
Usage: python -I overlay_check.py <image> <transcription.json> <out.png>"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
S = 2
im = Image.open(sys.argv[1]).convert('RGB')
im = im.resize((im.width * S, im.height * S), Image.LANCZOS)
d = ImageDraw.Draw(im)
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 18)
t = json.load(open(sys.argv[2]))
cols = [(220, 40, 40), (30, 120, 220)]
k = 0
for line in t['lines']:
    for w in line:
        for g in w:
            x0, y0, x1, y1 = [v * S for v in g['box']]
            c = cols[k % 2]; k += 1
            d.rectangle((x0, y0, x1, y1), outline=c, width=2)
            d.text((x0 + 2, y1 + 1), g['read'], fill=c, font=f)
for name, b in t['extra'].items():
    d.rectangle(tuple(v * S for v in b), outline=(0, 160, 0), width=2)
im.save(sys.argv[3])
