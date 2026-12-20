# Map fraction of LSB=1 among bright pixels per block (text grid + image)
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
bs = int(sys.argv[3])
H, W, _ = X.shape
m = X.min(2) >= 200
ones = (X & 1).sum(2)
gy, gx = H // bs, W // bs
out = np.zeros((gy, gx, 3), np.uint8)
lines = []
for j in range(gy):
    s = ''
    for i in range(gx):
        mm = m[j*bs:(j+1)*bs, i*bs:(i+1)*bs]
        n = mm.sum()
        if n < 20:
            s += ' .'; continue
        f = ones[j*bs:(j+1)*bs, i*bs:(i+1)*bs][mm].sum() / (3 * n)
        s += '%2d' % min(99, int(f * 10 + 0.5) * 1) if False else ' ' + str(min(9, int(f * 10)))
        out[j, i] = (int(f * 255), int(f * 255), 0)
    lines.append(s)
print('\n'.join(lines))
Image.fromarray(out).resize((gx * 8, gy * 8), Image.NEAREST).save(sys.argv[2])
