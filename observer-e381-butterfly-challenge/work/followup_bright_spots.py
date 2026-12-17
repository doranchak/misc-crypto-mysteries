# Follow-up post r/ciphers 1ym8rzb ("Butterfly" / "You"), image src/evpggjjx3x7i1.png.
# Locate the four brightest blobs (the solid green squares at the eyes and wing bases).
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage
a = np.asarray(Image.open((sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'evpggjjx3x7i1.png'))).convert('RGB')).astype(int)
g = a[:, :, 1]
for thr in (250, 240):
    lab, n = ndimage.label(g >= thr)
    sizes = ndimage.sum(np.ones_like(g), lab, range(1, n + 1))
    big = [i + 1 for i in np.argsort(-sizes)[:8]]
    print('G >= %d: %d blobs; largest:' % (thr, n))
    for i in big:
        ys, xs = np.where(lab == i)
        print('   size %5d  box x %d-%d y %d-%d  mean RGB %s' % (len(xs), xs.min(), xs.max(), ys.min(), ys.max(), a[ys, xs].mean(axis=0).round(1).tolist()))
