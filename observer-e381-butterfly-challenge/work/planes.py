# Render bit planes and contrast-stretched views of the post image.
import os
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, '..', 'results', 'planes'); os.makedirs(out, exist_ok=True)  # (large; regenerate on demand, not kept in repo)
img = np.array(Image.open(os.path.join(here, '..', 'src', 'c7b0r5oenj7i1.png')).convert('RGB')).astype(np.int32)
for c, name in enumerate('RGB'):
    for bit in range(4):
        p = ((img[:, :, c] >> bit) & 1) * 255
        Image.fromarray(p.astype(np.uint8)).save(os.path.join(out, f'{name}{bit}.png'))
# channel differences
for a, b in [(0,1),(1,2),(0,2)]:
    d = img[:, :, a] - img[:, :, b]
    print('diff', a, b, 'min', d.min(), 'max', d.max(), 'mean %.2f' % d.mean())
    dd = np.clip((d - d.min()) * 255 // max(1, d.max() - d.min()), 0, 255)
    Image.fromarray(dd.astype(np.uint8)).save(os.path.join(out, f'diff{a}{b}.png'))
# dark stretch: map 0..15 -> 0..255
g = img.mean(axis=2)
for lim in (8, 16, 32):
    s = np.clip(g * 255 / lim, 0, 255)
    Image.fromarray(s.astype(np.uint8)).save(os.path.join(out, f'dark{lim}.png'))
# histogram equalized
import cv2
eq = cv2.equalizeHist(g.astype(np.uint8))
Image.fromarray(eq).save(os.path.join(out, 'equalized.png'))
print('gray hist low values', np.bincount(g.astype(np.uint8).ravel(), minlength=256)[:40])
