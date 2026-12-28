# Overlay a hypothesised monospace cell grid on the upscaled thumbnail.
import sys
from PIL import Image, ImageDraw, ImageOps
src, out, x0, p, s = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
lines = [float(v) for v in sys.argv[6].split(',')]   # top-stroke row (thumb px) per line
Z = 16
im = Image.open(src).convert('L')
im = ImageOps.autocontrast(im, cutoff=1)
big = im.resize((im.width*Z, im.height*Z), Image.BICUBIC).convert('RGB')
dr = ImageDraw.Draw(big)
for yt in lines:
    for k in range(20):
        xl = x0 + k*p
        if xl > 138: break
        # pixel centres: thumb pixel i covers [i, i+1); stroke centre at i+0.5
        X0, X1 = (xl+0.5)*Z, (xl+s+0.5)*Z
        Y0, Y1 = (yt+0.5)*Z, (yt+s+0.5)*Z
        dr.rectangle([X0, Y0, X1, Y1], outline=(255,0,0) if k%2==0 else (0,120,255))
        dr.text((X0+2, Y0-14), str(k), fill=(0,140,0))
big.save(out)
