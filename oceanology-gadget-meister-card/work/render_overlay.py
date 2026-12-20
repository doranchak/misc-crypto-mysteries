# Draw the grille windows on the rectified photo of the OP's card and dim the filler.
import sys; sys.path.insert(0, sys.argv[1])
from PIL import Image, ImageDraw, ImageEnhance
import numpy as np
from grille import WINDOWS, MASK
im = Image.open(sys.argv[2]).convert("RGB")
xs = np.linspace(187, 1935, 14); ys = np.linspace(142, 1327, 7)
dx, dy = xs[1] - xs[0], ys[1] - ys[0]
dim = Image.blend(im, Image.new("RGB", im.size, (60, 52, 40)), 0.62)
out = dim.copy()
for r, a, b in WINDOWS:
    box = (int(xs[a] - dx * .48), int(ys[r] - dy * .36), int(xs[b] + dx * .48), int(ys[r] + dy * .36))
    out.paste(im.crop(box), box[:2])
d = ImageDraw.Draw(out)
COL = {2: (70, 160, 230), 3: (235, 196, 40), 4: (225, 80, 40), 5: (90, 180, 80)}
for r, a, b in WINDOWS:
    n = b - a + 1
    col = COL[n]
    if (r, a) == (6, 1): col = (225, 80, 40)   # NGA frame is red on the real card
    box = (int(xs[a] - dx * .48), int(ys[r] - dy * .36), int(xs[b] + dx * .48), int(ys[r] + dy * .36))
    d.rectangle(box, outline=col, width=9)
out.save(sys.argv[3], quality=88)
small = out.resize((1050, 750)); small.save(sys.argv[4], quality=85)
im.resize((1050, 750)).save(sys.argv[5], quality=85)
