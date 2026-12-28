import sys, json
from PIL import Image, ImageDraw
sys.path.insert(0, sys.argv[3])
from glyph_boxes import BOXES
im = Image.open(sys.argv[1]).convert('RGB')
c = im.crop((220, 430, 730, 640)).resize((1530, 630), Image.LANCZOS)
d = ImageDraw.Draw(c)
for k, (x0, y0, x1, y1) in BOXES.items():
    d.rectangle(((x0-220)*3, (y0-430)*3, (x1-220)*3, (y1-430)*3), outline=(220, 0, 0), width=2)
    d.text(((x0-220)*3+2, (y0-430)*3-12), k[-2:], fill=(0, 0, 200))
c.save(sys.argv[2])
