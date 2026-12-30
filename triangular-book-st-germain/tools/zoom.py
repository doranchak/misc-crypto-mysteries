# zoom.py scan x0 y0 x1 y1 out  -- coords in full/ image space (W=1700 crop)
import sys, numpy as np
from PIL import Image
n=sys.argv[1]; fx0,fy0,fx1,fy1=map(int,sys.argv[2:6]); out=sys.argv[6]
im = Image.open(f'jpg/{n}.jpg').convert('RGB')
if int(n) % 2 == 1: im = im.rotate(180)
a = np.asarray(im).astype(int)
bright = a.mean(-1); sat = a.max(-1) - a.min(-1)
ink = (bright < 150) | ((sat > 70) & (bright < 210))
ys, xs = np.nonzero(ink[100:-100, 300:-300])
sub = ink[100:-100, 300:-300]; r = np.nonzero(sub.sum(1) > 10)[0]; cc = np.nonzero(sub.sum(0) > 10)[0]; y0, y1 = r[0], r[-1]; x0, x1 = np.percentile(xs, [0.2, 99.8]).astype(int)
ox, oy = max(0, x0 + 300 - 40), max(0, y0 + 100 - 40)
s = min(1.0, 1700 / (x1 + 300 + 40 - ox))
c = im.crop((ox + int(fx0/s), oy + int(fy0/s), ox + int(fx1/s), oy + int(fy1/s)))
if c.width > 2300: c = c.resize((2300, int(c.height*2300/c.width)))
c.save(out, quality=92); print(c.size)
