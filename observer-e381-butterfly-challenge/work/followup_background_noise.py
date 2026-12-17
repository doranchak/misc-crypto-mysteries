# Follow-up post r/ciphers 1ym8rzb ("Butterfly" / "You"), image src/evpggjjx3x7i1.png.
# Is anything hidden in the near-black background? Embedded encrypted/compressed data would make the
# low bits ~50% ones, independent between neighbours and channels. Natural (generator/dither) noise is
# sparse and clumped. Also: value-pair balance (LSB replacement equalises counts of 2k and 2k+1).
import sys, os
import numpy as np
from PIL import Image
a = np.asarray(Image.open((sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'evpggjjx3x7i1.png'))).convert('RGB')).astype(int)
H, W, _ = a.shape
bg = (a.max(axis=2) <= 1)
# keep only rows/cols well away from the butterfly: pixels whose 15x15 neighbourhood is all background
from scipy.ndimage import minimum_filter
core = minimum_filter(bg.astype(np.uint8), size=15).astype(bool)
print('image %dx%d, background pixels (all channels <= 1): %d (%.1f%%), deep background: %d' % (W, H, bg.sum(), 100 * bg.mean(), core.sum()))
print('distinct colours in whole image:', len(np.unique(a.reshape(-1, 3), axis=0)))
for c, n in enumerate('RGB'):
    v = a[:, :, c]
    ones = v[core] == 1
    p = ones.mean()
    # horizontal neighbour agreement of the 0/1 value inside deep background
    m = core[:, 1:] & core[:, :-1]
    same = (v[:, 1:][m] == v[:, :-1][m]).mean()
    expect = p * p + (1 - p) * (1 - p)
    print('%s: P(value=1) in deep background %.3f; neighbour agreement %.3f (independent noise would give %.3f)' % (n, p, same, expect))
r, g, b = (a[:, :, c][core] == 1 for c in range(3))
print('cross-channel: P(G=1|R=1) %.3f vs P(G=1) %.3f; P(B=1|R=1) %.3f vs P(B=1) %.3f' % (g[r].mean(), g.mean(), b[r].mean(), b.mean()))
print('value-pair balance over the whole image (LSB replacement makes n(2k) ~ n(2k+1)):')
for c, n in enumerate('RGB'):
    h = np.bincount(a[:, :, c].ravel(), minlength=256)
    print('  %s ' % n + ' '.join('%d:%d/%d' % (k, h[2 * k], h[2 * k + 1]) for k in range(5)))
