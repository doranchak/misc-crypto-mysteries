# Contrast-stretch the bottom-right corner of the #themayor tweet images to reveal the hidden word
import sys
import numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('L')
w, h = im.size
c = im.crop((int(w * 0.70) + 200, int(h * 0.88) + 100, w - 5, h - 5))
a = np.asarray(c).astype(float)
lo, hi = a.min(), np.percentile(a, 99.5)
a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1) * 255
Image.fromarray(a.astype('uint8')).resize((c.width * 2, c.height * 2), Image.LANCZOS).save(dst)
