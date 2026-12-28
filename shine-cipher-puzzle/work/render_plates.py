# Draw the plate map (lattice coordinates) for inspection.
import sys, json
from PIL import Image, ImageDraw, ImageFont
PL, GRID, OUT = sys.argv[1:4]
G = json.load(open(GRID)); y0, h, x0, s = G['y0'], G['h'], G['x0'], G['s']
P = lambda p, q: (x0 + p * s + q * s / 2, y0 + q * h)
img = Image.new('RGB', (1160, 1170), (30, 30, 30)); d = ImageDraw.Draw(img)
for a, b, up, c in json.load(open(PL)):
    V = [(a, b + 1), (a + 1, b + 1), (a + 1, b)] if up else [(a, b), (a + 1, b), (a, b + 1)]
    col = {1: (235, 235, 235), 0: (70, 70, 70), -1: (230, 120, 0)}[c]
    d.polygon([P(*v) for v in V], fill=col, outline=(130, 130, 130))
# label lattice points every 2
for q in range(0, 29, 2):
    for p in range(-20, 40, 2):
        x, y = P(p, q)
        if 64 < x < 1098 and 64 < y < 1106:
            d.text((x + 2, y + 1), f'{p},{q}', fill=(255, 0, 0))
img.save(OUT)
