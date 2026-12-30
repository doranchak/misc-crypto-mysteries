"""Zoom arbitrary boxes: python3.11 -I work/zoom_box.py SRC OUT.png S x0,y0,x1,y1 [x0,y0,x1,y1 ...]"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
src = ImageEnhance.Contrast(Image.open(sys.argv[1]).convert('RGB')).enhance(1.4)
S = int(sys.argv[3]); boxes = [tuple(map(int, a.split(','))) for a in sys.argv[4:]]
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 18)
tiles = []
for x0, y0, x1, y1 in boxes:
    t = src.crop((x0, y0, x1, y1)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.LANCZOS)
    c = Image.new('RGB', (t.width, t.height + 22), 'white'); c.paste(t, (0, 22))
    d = ImageDraw.Draw(c)
    for x in range(x0, x1):
        if x % 5 == 0:
            d.line([((x - x0) * S, 12 if x % 10 else 2), ((x - x0) * S, 22)], fill='red')
            if x % 10 == 0: d.text(((x - x0) * S + 2, 0), str(x), fill='red', font=font)
    tiles.append(c)
W = max(t.width for t in tiles); H = sum(t.height for t in tiles)
out = Image.new('RGB', (W, H), 'white'); y = 0
for t in tiles: out.paste(t, (0, y)); y += t.height
out.save(sys.argv[2])
