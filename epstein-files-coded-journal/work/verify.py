"""Render an enhanced crop with candidate T/B rows printed under it, for visual checking.
usage: verify.py IMG OUT mode y0:y1 x0:x1 scale "candidate plaintext" ["candidate 2" ...]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from strips import enhance
from railfence import encode
img, out, mode, yr, xr, scale = sys.argv[1:7]
cands = sys.argv[7:]
y0, y1 = map(int, yr.split(':')); x0, x1 = map(int, xr.split(':')); scale = float(scale)
c = enhance(Image.open(img).convert('RGB').crop((x0, y0, x1, y1)), mode).convert('RGB')
c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
try: f = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 22)
except Exception: f = ImageFont.load_default()
lines = []
for s in cands:
    t, b = encode(s); lines += [' '.join(t), ' '.join(b), '']
W = max(c.width, max((int(f.getlength(l)) + 20 for l in lines), default=0))
im = Image.new('RGB', (W, c.height + 28 * len(lines) + 10), 'white'); im.paste(c, (0, 0))
d = ImageDraw.Draw(im)
for k, l in enumerate(lines): d.text((10, c.height + 8 + 28 * k), l, fill=(200, 0, 0), font=f)
im.save(out); print(out, im.size)
