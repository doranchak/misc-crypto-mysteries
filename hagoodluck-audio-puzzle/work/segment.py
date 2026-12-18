# Segment the recovered image into text lines and glyph boxes
import sys, json, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1])) == 0   # True = black
H, W = a.shape
# ignore the right-hand border bar (last columns) when finding lines
body = a[:, :3180]
rowsum = body.sum(1)
bands = []
inb = False
for y in range(H):
    if rowsum[y] > 0 and not inb: y0 = y; inb = True
    elif rowsum[y] == 0 and inb: bands.append((y0, y)); inb = False
if inb: bands.append((y0, H))
print('bands', len(bands))
for b in bands: print(b, b[1]-b[0])
