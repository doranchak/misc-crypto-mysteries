# Histogram of DCT coefficients (rounded to 0.5) for a few (u,v) to read off JPEG quant steps
import sys
from PIL import Image
import numpy as np
from scipy.fft import dctn
a = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(float)
Y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2] - 128
H, W = Y.shape
blocks = Y[:H // 8 * 8, :W // 8 * 8].reshape(H // 8, 8, W // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8)
D = np.array([dctn(b, norm='ortho') for b in blocks])
for (u, v) in [(0, 1), (1, 0), (1, 1), (0, 2), (2, 0), (0, 3), (3, 0), (2, 2), (0, 4), (4, 4)]:
    c = D[:, u, v]
    c = c[np.abs(c) > 1.5]
    h, e = np.histogram(np.abs(c), bins=np.arange(1.5, 40, 0.5))
    top = sorted(zip(h, e[:-1]), reverse=True)[:8]
    print((u, v), len(c), sorted([(round(x + 0.25, 2), n) for n, x in top]))
