# Build the small report figures in ../img from the source image (bit plane, dark stretch, channel difference, mark crops).
import os
import numpy as np
from PIL import Image, ImageOps
here = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(here, '..', 'src', 'c7b0r5oenj7i1.png')
out = os.path.join(here, '..', 'img')
im = Image.open(src).convert('RGB')
a = np.array(im).astype(np.int32)
im.save(os.path.join(out, 'butterflies_preview.jpg'), quality=85)
def save(arr, name, w=768):
    Image.fromarray(arr.astype(np.uint8)).resize((w, w * arr.shape[0] // arr.shape[1]), Image.LANCZOS if 'lsb' not in name else Image.NEAREST).save(os.path.join(out, name), quality=85)
lsb = ((a[:, :, 0] & 1) * 255)[:256, :384]          # top-left corner of red LSB plane at 1:1 (upscaled 2x)
Image.fromarray(lsb.astype(np.uint8)).resize((768, 512), Image.NEAREST).save(os.path.join(out, 'fig_lsb_red_corner.png'))
g = a.mean(axis=2)
save(np.clip(g * 255 / 16, 0, 255), 'fig_dark16.jpg')
d = a[:, :, 1] - a[:, :, 2]
save(np.clip((d + 16) * 8, 0, 255), 'fig_diff_gb.jpg')
for k, b in {'p2top': (840, 0, 1030, 60), 'p4left': (0, 330, 120, 600), 'p6right': (1380, 440, 1536, 520)}.items():
    c = ImageOps.autocontrast(im.crop(b).convert('L'), cutoff=1)
    c.resize((c.width * 3, c.height * 3), Image.NEAREST).save(os.path.join(out, 'fig_mark_%s.png' % k))
print('figures written')
