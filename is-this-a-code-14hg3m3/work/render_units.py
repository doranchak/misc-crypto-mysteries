# Render each text line in 3 stacked parts with numbered unit boxes, for labelling
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB')
D = json.load(open(sys.argv[2])); units = D['units']
outdir = sys.argv[3]; os.makedirs(outdir, exist_ok=True)
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 22)
sc = 1.4
lines = sorted(set(u['line'] for u in units))
only = set(int(v) for v in sys.argv[4].split(',')) if len(sys.argv) > 4 else None
for k in lines:
    if only and k + 1 not in only: continue
    us = [u for u in units if u['line'] == k]
    X0 = min(u['x0'] for u in us) - 10; X1 = max(u['x1'] for u in us) + 10
    n = 3; w = (X1 - X0) / n
    parts = []
    for p in range(n):
        a0 = int(X0 + p * w) - 20; a1 = int(X0 + (p + 1) * w) + 20
        sel = [u for u in us if u['x1'] > a0 and u['x0'] < a1]
        y0 = min(u['y0'] for u in sel) - 40; y1 = max(u['y1'] for u in sel) + 10
        c = im.crop((a0, y0, a1, y1)).resize((int((a1 - a0) * sc), int((y1 - y0) * sc)))
        d = ImageDraw.Draw(c)
        for u in sel:
            bx = [(u['x0'] - a0) * sc, (u['y0'] - y0) * sc, (u['x1'] - a0) * sc, (u['y1'] - y0) * sc]
            d.rectangle(bx, outline=(255, 140, 0), width=1)
            d.text((bx[0] + 2, 2 + (u['idx'] % 2) * 18), str(u['idx']), fill=(220, 0, 0), font=font)
        parts.append(c)
    W = max(c.width for c in parts); H = sum(c.height for c in parts) + 8 * n
    out = Image.new('RGB', (W, H), 'white'); y = 0
    for c in parts:
        out.paste(c, (0, y)); y += c.height + 8
    out.save(f"{outdir}/line{k+1:02d}.jpg", quality=88)
