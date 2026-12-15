"""For image-verification: tile every cell of each glyph class (per the transcription) on one line per class."""
import sys, json
sys.path.insert(0, sys.argv[4])
from parse_tx import load
from PIL import Image, ImageDraw, ImageFont
src, gridf, txf, _, outpref = sys.argv[1:6]
groups = sys.argv[6].split(',') if len(sys.argv) > 6 else None
im = Image.open(src).convert('RGB')
G = json.load(open(gridf)); bands, cols = G['bands'], G['cols']
rows = load(txf)
by = {}
for r in rows:
    for x in r: by.setdefault(x['g'], []).append(x)
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 16)
S = 78
classes = sorted(by, key=lambda g: -len(by[g]))
pages = [classes[i:i + 4] for i in range(0, len(classes), 4)]
for pi, pg in enumerate(pages):
    lines = []
    for g in pg:
        xs = by[g]
        for k in range(0, len(xs), 18): lines.append((g, xs[k:k + 18]))
    sheet = Image.new('RGB', (40 + 18 * S, len(lines) * (S + 16)), 'white')
    d = ImageDraw.Draw(sheet)
    for li, (g, xs) in enumerate(lines):
        y = li * (S + 16)
        d.text((4, y + 30), g, fill=(0, 0, 200), font=f)
        for k, x in enumerate(xs):
            yc = sum(bands[x['row'] - 1]) // 2
            if x['ins']:
                xc = (cols[int(x['col']) - 1] + cols[int(x['col'])]) // 2; yc -= 30
            else:
                xc = cols[x['col'] - 1]
            cell = im.crop((xc - 58, yc - 58, xc + 58, yc + 58)).resize((S, S))
            sheet.paste(cell, (40 + k * S, y + 14))
            d.text((40 + k * S + 2, y), '%d,%s' % (x['row'], str(x['col']).replace('.5', '+')), fill=(0, 110, 0), font=f)
    sheet.save('%s_%d.png' % (outpref, pi))
    print('%s_%d.png' % (outpref, pi), pg)
