"""Draw the unique Numberlink solution over the puzzle image, with each path's grey-star count and letter.
Usage: python3.11 -I render.py <image> <solution.json> <plaintext> <out.png>"""
import sys, json, colorsys
from PIL import Image, ImageDraw, ImageFont
img, solf, pt, out = sys.argv[1:5]
sol = json.load(open(solf))
im = Image.open(img).convert('RGB')
W = im.width; n = sol['n']; cell = W / n
ovl = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(ovl)
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', int(cell*0.42))
except Exception:
    font = ImageFont.load_default()
K = len(sol['paths'])
for k, p in enumerate(sol['paths']):
    h = (k * 0.618034) % 1
    r, g, b = [int(255*v) for v in colorsys.hsv_to_rgb(h, 0.75, 1.0)]
    pts = [((c+0.5)*cell, (rr+0.5)*cell) for rr, c in p]
    dl.line(pts, fill=(r, g, b, 200), width=int(cell*0.22), joint='curve')
    m = p[len(p)//2]
    x, y = (m[1]+0.5)*cell, (m[0]+0.5)*cell
    lab = f'{len(p)-2}{pt[k]}'
    tw = d.textlength(lab, font=font)
    d.rounded_rectangle([x-tw/2-4, y-cell*0.28, x+tw/2+4, y+cell*0.28], radius=6, fill=(0, 0, 0, 210))
    d.text((x, y), lab, font=font, fill=(255, 255, 255, 255), anchor='mm')
lines = Image.alpha_composite(im.convert('RGBA'), ovl)
# put the star pixels back on top of the lines, then the labels on top of everything
import numpy as np
a = np.array(im); bg = ((a == 0).all(-1)) | ((a == (40, 35, 28)).all(-1))
L = np.array(lines); L[~bg, :3] = a[~bg]; L[~bg, 3] = 255
Image.alpha_composite(Image.fromarray(L), ov).convert('RGB').save(out)
print('saved', out)
