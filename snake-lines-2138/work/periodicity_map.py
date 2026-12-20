# Map where the natural 8-pixel LSB periodicity (AI-generator grid) survives; payload regions lose it
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
out = sys.argv[2]; bs = int(sys.argv[3])
H, W, _ = X.shape
m = X.min(2) >= 200
L = X & 1
agree = np.zeros((H, W)); valid = np.zeros((H, W), bool)
for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
    sh = np.roll(np.roll(L, dy, 0), dx, 1); shm = np.roll(np.roll(m, dy, 0), dx, 1)
    v = m & shm
    agree += np.where(v, (sh == L).mean(2), 0); valid |= v
cnt = np.zeros((H, W))
for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
    shm = np.roll(np.roll(m, dy, 0), dx, 1); cnt += (m & shm)
score = np.where(cnt > 0, agree / np.maximum(cnt, 1), np.nan)
gy, gx = H // bs, W // bs
img = np.zeros((gy, gx, 3), np.uint8)
txt = []
for j in range(gy):
    s = ''
    for i in range(gx):
        blk = score[j*bs:(j+1)*bs, i*bs:(i+1)*bs]
        v = blk[~np.isnan(blk)]
        if len(v) < 10: s += '.'; continue
        f = v.mean()
        s += str(min(9, max(0, int((f - 0.5) * 20))))
        img[j, i] = (0, int(255 * min(1, max(0, (f - 0.5) * 2))), 255 - int(255 * min(1, max(0, (f - 0.5) * 2))))
    txt.append(s)
print('\n'.join(txt))
Image.fromarray(img).resize((gx * (1536 // gx), gy * (1024 // gy)), Image.NEAREST).save(out)
