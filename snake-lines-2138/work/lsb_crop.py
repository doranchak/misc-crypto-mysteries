# Render LSB (RGB) of bright pixels only, cropped and scaled, for visual comparison
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
x0, y0, x1, y1, sc = map(int, sys.argv[3:8])
mask = X.min(2) >= 200
L = (X & 1) * 255
L[~mask] = [40, 0, 40]
im = Image.fromarray(L[y0:y1, x0:x1].astype(np.uint8)).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
im.save(sys.argv[2])
