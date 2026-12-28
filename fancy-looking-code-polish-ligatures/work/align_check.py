# Estimate the affine map between the hi-res Threads photo and the Reddit screenshot (and the annotated comment images)
import sys, numpy as np, cv2
from PIL import Image
hi = np.array(Image.open('src/threads/DSaeBhijVRs_note_3252x1829.webp').convert('L'))
sc = np.array(Image.open('src/reddit/t27t6e6tx38g1.jpg').convert('L'))
# brute-force scale/offset search on downsampled hi-res vs screenshot photo region
best = None
for s in np.arange(0.368, 0.382, 0.001):
    small = cv2.resize(hi, (int(hi.shape[1] * s), int(hi.shape[0] * s)), interpolation=cv2.INTER_AREA)
    tpl = small[60:-60, 60:-60]
    res = cv2.matchTemplate(sc, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    if best is None or mx > best[0]: best = (mx, s, loc[0] - 60 * 1, loc[1] - 60 * 1)
print('screenshot: score %.3f scale %.4f offset %s' % (best[0], best[1], best[2:]))
