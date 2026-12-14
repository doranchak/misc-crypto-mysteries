"""Draw numbered component boxes on each line strip for manual glyph grouping.
Usage: python3.11 -I annotate.py IMG COMPONENTS_JSON OUTDIR"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB')
c = json.load(open(sys.argv[2]))
bands = [(1000,1180,'L1'),(1180,1300,'L1c'),(1380,1580,'L2'),(1640,1830,'L3'),(1920,2120,'L4'),(2220,2400,'L5'),(2530,2720,'L6')]
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
for y0, y1, nm in bands:
    cs = sorted([d for d in c if y0 <= d['cy'] < y1], key=lambda d: d['x'])
    xs0 = 120; xs1 = 2980
    strip = im.crop((xs0, y0 - 40, xs1, y1 + 40)).copy()
    dr = ImageDraw.Draw(strip)
    for i, d in enumerate(cs):
        bx = (d['x'] - xs0, d['y'] - y0 + 40, d['x'] - xs0 + d['w'], d['y'] - y0 + 40 + d['h'])
        dr.rectangle(bx, outline=(255, 0, 0), width=2)
        dr.text((bx[0], 2 if i % 2 == 0 else 22), str(i), fill=(0, 0, 255), font=font)
    # split into two halves for viewing
    w = strip.width
    strip.crop((0, 0, w // 2 + 60, strip.height)).save(f'{sys.argv[3]}/{nm}_a.png')
    strip.crop((w // 2 - 60, 0, w, strip.height)).save(f'{sys.argv[3]}/{nm}_b.png')
