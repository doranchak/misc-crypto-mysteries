import sys
from PIL import Image, ImageOps, ImageEnhance
src, out, x0, y0, x1, y1, scale = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]), float(sys.argv[7])
im = Image.open(src).convert('L').crop((x0, y0, x1, y1))
im = ImageOps.autocontrast(im, cutoff=1)
im = ImageEnhance.Contrast(im).enhance(2.0)
im = im.resize((int(im.width*scale), int(im.height*scale)), Image.LANCZOS)
im.save(out, quality=92)
print(im.size)
