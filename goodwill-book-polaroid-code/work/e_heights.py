"""Relative height of the circle in each class-E glyph (0 = stick top, 1 = stick bottom)."""
import sys
import numpy as np
from PIL import Image
X = [287, 328, 362, 393, 427, 467, 503, 537, 570, 603, 710, 737, 768, 803, 920, 948, 982, 1027, 1070, 1110, 1152,
     1187, 1220, 1253, 1283, 1317, 1355, 1390, 1420, 1455, 1492, 1528, 1560, 1590, 1626]
SEQ = "ABBCDEAEDEBCDEACFAADDCBCBDEDDAEDEAC"
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
red = a[:, :, 0] - (a[:, :, 1] + a[:, :, 2]) / 2
for i, g in enumerate(SEQ):
    if g != 'E': continue
    x = X[i]
    win = red[1680:1860, x - 14:x + 14]
    thr = max(12, np.percentile(win, 97) * 0.45)
    m = win > thr
    rows = np.nonzero(m.any(1))[0]
    top, bot = rows.min(), rows.max()
    width = m.sum(1)
    # circle = rows with the widest ink, smoothed
    w = np.convolve(width, np.ones(7) / 7, 'same')
    c = int(np.argmax(w))
    print('glyph %2d  stick %3d-%3d  circle centre %3d  relative %.2f' % (i + 1, top, bot, c, (c - top) / (bot - top)))
