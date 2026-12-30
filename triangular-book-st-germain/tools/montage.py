# montage.py out.jpg  scan:fx0:fy0:fx1:fy1:label ...   (full/ coords)  or  scan@ox0:oy0:ox1:oy1:label (orig oriented coords)
import sys, numpy as np
from PIL import Image, ImageDraw
def page(n):
    im = Image.open(f'jpg/{n}.jpg').convert('RGB')
    if int(n) % 2 == 1: im = im.rotate(180)
    return im
def tf(im):
    a = np.asarray(im).astype(int); bright = a.mean(-1); sat = a.max(-1) - a.min(-1)
    ink = (bright < 150) | ((sat > 70) & (bright < 210))
    ys, xs = np.nonzero(ink[100:-100, 300:-300])
    sub = ink[100:-100, 300:-300]; r = np.nonzero(sub.sum(1) > 10)[0]; y0 = r[0]
    x0, x1 = np.percentile(xs, [0.2, 99.8]).astype(int)
    ox, oy = max(0, x0 + 300 - 40), max(0, y0 + 100 - 40)
    s = min(1.0, 1700 / (x1 + 300 + 40 - ox)); return ox, oy, s
tiles = []
for spec in sys.argv[2:]:
    if '@' in spec:
        n, rest = spec.split('@'); *c, lab = rest.split(':'); c = list(map(int, c)); im = page(n)
    else:
        n, *c, lab = spec.split(':'); c = list(map(int, c)); im = page(n); ox, oy, s = tf(im)
        c = [ox + int(c[0]/s), oy + int(c[1]/s), ox + int(c[2]/s), oy + int(c[3]/s)]
    t = im.crop(tuple(c)); h = 220; t = t.resize((max(1, int(t.width*h/t.height)), h)); tiles.append((t, lab))
W = sum(t.width + 12 for t, _ in tiles); m = Image.new('RGB', (W, 250), 'white'); d = ImageDraw.Draw(m); x = 0
for t, lab in tiles:
    m.paste(t, (x, 0)); d.text((x + 4, 228), lab, fill='black'); x += t.width + 12
m.save(sys.argv[1], quality=90); print(m.size)
