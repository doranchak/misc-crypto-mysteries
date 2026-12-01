import json, sys
from PIL import Image, ImageDraw, ImageFont
im = Image.open('../original.jpg').convert('L')
G = json.load(open('glyphs.json'))
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 22)
letters = sys.argv[2].split(',')
C = 56; per = 18
rows = []
for L in letters:
    inst = [g for g in G if g['tok'] == L]
    for k in range(0, max(1, len(inst)), per):
        rows.append((L, inst[k:k + per]))
out = Image.new('L', (60 + per * (C + 4), len(rows) * (C + 4)), 255)
d = ImageDraw.Draw(out)
for r, (L, inst) in enumerate(rows):
    y = r * (C + 4); d.text((4, y + 14), L, fill=0, font=f)
    for j, g in enumerate(inst):
        x0, y0, x1, y1 = g['box']; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; h = max(x1 - x0, y1 - y0, 20) / 2 + 2
        c = im.crop((int(cx - h), int(cy - h), int(cx + h), int(cy + h))).resize((C, C), Image.LANCZOS)
        out.paste(c, (60 + j * (C + 4), y))
out.save(sys.argv[1])
