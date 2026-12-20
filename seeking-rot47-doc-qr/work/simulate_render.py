# Simulate the degradation: V2 QR (+3 quiet) -> 67x72 px area average -> blur -> levels 0..3 -> round
import sys
from PIL import Image
import numpy as np, segno
from scipy.ndimage import gaussian_filter
text = sys.argv[1]; sig = float(sys.argv[2]); out = sys.argv[3]
q = segno.make_qr(text, version=2, error='l', boost_error=False)
g = np.array([[int(b) for b in row] for row in q.matrix])
big = np.pad(1 - g, 3, constant_values=1).astype(float)      # 1 = light
hi = np.kron(big, np.ones((72, 67)))                          # 31*72 x 31*67 -> exact area-average to 72x67 later
img = hi.reshape(72, 31, 67, 31).mean(axis=(1, 3))
img = gaussian_filter(img, sig)
lv = np.round(0.9 + 2.2 * img).clip(0, 4)
Z = 10
v = Image.fromarray((np.clip(lv / 3, 0, 1) * 255).astype('uint8')).resize((67 * Z, 72 * Z), Image.NEAREST)
v.save(out)
print(np.unique(lv, return_counts=True))
