import sys, os, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
W = int(os.environ.get("W", "1700"))
for n in sys.argv[3:]:
    im = Image.open(f'{src}/{n}.jpg').convert('RGB')
    if int(n) % 2 == 1: im = im.rotate(180)
    a = np.asarray(im).astype(int)
    bright = a.mean(-1); sat = a.max(-1) - a.min(-1)
    ink = (bright < 150) | ((sat > 70) & (bright < 210))
    ys, xs = np.nonzero(ink[100:-100, 300:-300])
    # robust bbox
    sub = ink[100:-100, 300:-300]; r = np.nonzero(sub.sum(1) > 10)[0]; cc = np.nonzero(sub.sum(0) > 10)[0]; y0, y1 = r[0], r[-1]; x0, x1 = np.percentile(xs, [0.2, 99.8]).astype(int)
    c = im.crop((max(0, x0 + 300 - 40), max(0, y0 + 100 - 40), x1 + 300 + 40, y1 + 100 + 40))
    s = min(1.0, W / c.width)
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    c.save(f'{out}/{n}.jpg', quality=90)
    print(n, c.size, "off", max(0, x0 + 300 - 40), max(0, y0 + 100 - 40), "scale", round(s,4))
