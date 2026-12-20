"""crop.py IMG x0 y0 x1 y1 SCALE OUT [rot]  -- crop + upscale (+ optional rotation degrees CCW)"""
import sys
from PIL import Image, ImageOps
f, x0, y0, x1, y1, sc, out = sys.argv[1:8]
im = Image.open(f).convert('RGB').crop((int(x0), int(y0), int(x1), int(y1)))
if len(sys.argv) > 8: im = im.rotate(float(sys.argv[8]), expand=True)
sc = float(sc)
im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
im.save(out)
