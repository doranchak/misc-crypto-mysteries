# Follow-up post r/ciphers 1ym8rzb ("Butterfly" / "You"), image src/evpggjjx3x7i1.png.
# Visual checks: dark-level stretch, per-channel bit planes, channel differences.
import sys, os
import numpy as np
from PIL import Image
src = (sys.argv[1] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'evpggjjx3x7i1.png'))
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'followup_planes')  # large PNGs, not kept
os.makedirs(out, exist_ok=True)
a = np.asarray(Image.open(src).convert('RGB')).astype(int)
print('shape', a.shape)
for ch, name in enumerate('RGB'):
    c = a[:, :, ch]
    print(name, 'min', c.min(), 'max', c.max(), 'mean %.2f' % c.mean(), 'hist0-7', [int((c == v).sum()) for v in range(8)])
    for bit in range(3):
        Image.fromarray(((c >> bit) & 1).astype(np.uint8) * 255).save(f'{out}/plane_{name}{bit}.png')
for lo, hi in [(0, 4), (0, 16)]:
    s = np.clip((a - lo) * 255 // max(1, hi - lo), 0, 255).astype(np.uint8)
    Image.fromarray(s).save(f'{out}/stretch_{lo}_{hi}.png')
d = np.clip((a[:, :, 0] - a[:, :, 2]) * 8 + 128, 0, 255).astype(np.uint8)
Image.fromarray(d).save(f'{out}/diff_r_b.png')
d = np.clip(np.abs(a[:, :, 1] - (a[:, :, 0] * 0 + a[:, :, 1])) , 0, 255).astype(np.uint8)
