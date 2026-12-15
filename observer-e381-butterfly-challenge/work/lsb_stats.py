# Steganalysis statistics: chi-square pair-of-values test and RS-like LSB/bit1 comparison per region.
import os
import numpy as np
from PIL import Image
from scipy.stats import chi2
here = os.path.dirname(os.path.abspath(__file__))
img = np.array(Image.open(os.path.join(here, '..', 'src', 'c7b0r5oenj7i1.png')).convert('RGB')).astype(np.int32)
H, W, _ = img.shape
flat = img.reshape(-1, 3)
def chisq(vals):
    h = np.bincount(vals, minlength=256).astype(float)
    e = (h[0::2] + h[1::2]) / 2
    o = h[0::2]
    m = e > 5
    x = ((o[m] - e[m]) ** 2 / e[m]).sum()
    return 1 - chi2.cdf(x, m.sum() - 1)   # p near 1 = pairs equalised (embedding suspected)
print('chi-square p (1 = LSB embedding suspected) on cumulative prefixes of the pixel stream:')
for frac in (0.01, 0.05, 0.1, 0.25, 0.5, 1.0):
    n = int(len(flat) * frac)
    print('  first %5.1f%%  R %.3f  G %.3f  B %.3f' % (frac * 100, *[chisq(flat[:n, c]) for c in range(3)]))
# neighbour correlation of bit planes (natural image: bit1 more correlated than bit0; random embedding kills bit0 corr)
for c in range(3):
    for b in range(3):
        p = (img[:, :, c] >> b) & 1
        same = (p[:, 1:] == p[:, :-1]).mean()
        print('chan %s bit%d horizontal agreement %.4f' % ('RGB'[c], b, same))
# planted control: embed 20 kB of ASCII into a copy and re-run chi-square on the first 1%
rng = np.random.default_rng(1)
ctrl = flat.copy()
msg = rng.integers(32, 127, 20000, dtype=np.uint8)
bits = np.unpackbits(msg)
ctrl_r = ctrl.reshape(-1)
ctrl_r[:len(bits)] = (ctrl_r[:len(bits)] & ~1) | bits
n = len(bits) // 3
print('control (160 kbit ASCII planted sequentially): first %d px  p = %.3f %.3f %.3f' % (n, *[chisq(ctrl_r.reshape(-1, 3)[:n, c]) for c in range(3)]))
print('same region, original image: p = %.3f %.3f %.3f' % tuple(chisq(flat[:n, c]) for c in range(3)))
