# Overlay a hypothesised module grid (and expected function-pattern dark modules) on the zoomed QR
import sys
sys.path.insert(0, sys.argv[1])
from PIL import Image, ImageDraw
import numpy as np
from qrlib import function_map
img, out = sys.argv[2], sys.argv[3]
x0, y0, sx, sy = map(float, sys.argv[4:8])
ver = int(sys.argv[8]) if len(sys.argv) > 8 else 2
n = 17 + 4 * ver
a = np.array(Image.open(img))[..., 0].astype(float)
X0, Y0, X1, Y1 = 440, 172, 518, 256
Z = 12
c = np.clip(a[Y0:Y1, X0:X1] / 3.0, 0, 1) * 255
im = Image.fromarray(c.astype('uint8')).resize(((X1 - X0) * Z, (Y1 - Y0) * Z), Image.NEAREST).convert('RGB')
d = ImageDraw.Draw(im)
for k in range(n + 1):
    x = (x0 + k * sx - X0) * Z; d.line([(x, (y0 - Y0) * Z), (x, (y0 + n * sy - Y0) * Z)], fill=(255, 0, 0), width=1)
    y = (y0 + k * sy - Y0) * Z; d.line([((x0 - X0) * Z, y), ((x0 + n * sx - X0) * Z, y)], fill=(255, 0, 0), width=1)
known, val, f1, f2 = function_map(ver)
for i in range(n):
    for j in range(n):
        if known[i, j]:
            cx = (x0 + (j + 0.5) * sx - X0) * Z; cy = (y0 + (i + 0.5) * sy - Y0) * Z
            col = (0, 120, 255) if val[i, j] else (0, 200, 0)
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=col)
im.save(out)
