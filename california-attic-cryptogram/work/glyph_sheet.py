"""Cut glyph crops (img/glyphs/<id>_<k>.png) and a labelled contact sheet."""
import os, sys
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from glyph_boxes import GBOX
from transcription import GLYPHS
root = os.path.join(here, '..')
im = Image.open(os.path.join(root, 'src', 'schmeh', 'Gelotti-Cryptogram-3.jpg')).convert('RGB')
os.makedirs(os.path.join(root, 'img', 'glyphs'), exist_ok=True)
tiles = []
for g, boxes in GBOX.items():
    for k, b in enumerate(boxes):
        c = im.crop(b)
        s = 3 if g not in ('box', 'struck') else 2
        c = c.resize((c.width * s, c.height * s), Image.LANCZOS)
        c.save(os.path.join(root, 'img', 'glyphs', f'{g}_{k}.jpg'), quality=90)
        tiles.append((f'{g}:{GLYPHS[g][1]}', c))
W = 1400; x = y = 0; rowh = 0; pos = []
for lab, c in tiles:
    if x + c.width + 10 > W: x = 0; y += rowh + 22; rowh = 0
    pos.append((x, y, lab, c)); x += c.width + 12; rowh = max(rowh, c.height)
sheet = Image.new('RGB', (W, y + rowh + 24), 'white'); d = ImageDraw.Draw(sheet)
for x, y, lab, c in pos:
    sheet.paste(c, (x, y)); d.text((x, y + c.height + 2), lab, fill=(200, 0, 0))
sheet.save(sys.argv[1], quality=88)
