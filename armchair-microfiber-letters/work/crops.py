import sys
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
src, out, x0,y0,x1,y1, scale = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]), float(sys.argv[7])
im = Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
mode = sys.argv[8] if len(sys.argv)>8 else 'plain'
if mode != 'plain':
    g = ImageOps.grayscale(im)
    if mode in ('eq','eqflip','eqinv'):
        # local contrast: subtract heavy blur
        bl = g.filter(ImageFilter.GaussianBlur(25))
        import numpy as np
        a = np.asarray(g, float) - np.asarray(bl, float)
        a = (a - a.min())/(a.max()-a.min())*255
        g = Image.fromarray(a.astype('uint8'))
        g = ImageOps.autocontrast(g, cutoff=1)
        if mode=='eqflip': g = ImageOps.mirror(g)
        if mode=='eqinv': g = ImageOps.invert(g)
    im = g
im = im.resize((int(im.width*scale), int(im.height*scale)), Image.LANCZOS)
im.save(out)
