# Figures for the report: photo with the G-xor-B floor votes painted red (2x max-pooled),
# and a closeup of the first three panes.
import sys
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGB')).astype(int)
vote = ((im[:, :, 1] & 1) ^ (im[:, :, 2] & 1)).astype(np.uint8)
H, W = vote.shape
pooled = vote[:H//2*2, :W//2*2].reshape(H//2, 2, W//2, 2).max(axis=(1, 3))
small = np.array(Image.fromarray(im.astype(np.uint8)).resize((W//2, H//2), Image.LANCZOS)).astype(float)
base = 255 - (255 - small) * 0.35
base[pooled == 1] = [200, 30, 30]
Image.fromarray(base.astype(np.uint8)).save(out + '/vote_overlay.jpg', quality=88)
# closeup: 3 panes of the first row, 12x magnified, pane outlines
x0, y0, w, h = 60, 80, 120, 36
crop = vote[y0:y0+h, x0:x0+w]
rgb = np.full((h, w, 3), 245, np.uint8); rgb[crop == 1] = [200, 30, 30]
big = np.array(Image.fromarray(rgb).resize((w*8, h*8), Image.NEAREST))
for i in range(3):
    cx, cy = 83 + 37*i - x0, 97 - y0
    xa, xb, ya, yb = (cx-3)*8, (cx+4)*8-1, (cy-3)*8, (cy+4)*8-1
    big[ya:yb+1, [xa, xb]] = [40, 90, 160]; big[[ya, yb], xa:xb+1] = [40, 90, 160]
Image.fromarray(big).save(out + '/pane_closeup.png')
