import sys, numpy as np
from PIL import Image, ImageOps
from scipy.signal import fftconvolve
src, out, r, iters = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
im = Image.open(src).convert('L')
a = np.asarray(im, dtype=np.float64)
a = (a - a.min()) / (a.max() - a.min())
a = 1.0 - a  # ink positive
a = a - np.percentile(a, 30); a = np.clip(a, 0, None) + 1e-3
R = int(np.ceil(r))
y, x = np.mgrid[-R:R+1, -R:R+1]
psf = (x*x + y*y <= r*r).astype(float); psf /= psf.sum()
psf_m = psf[::-1, ::-1]
u = np.full_like(a, a.mean())
for i in range(iters):
    conv = fftconvolve(u, psf, mode='same') + 1e-6
    u = u * fftconvolve(a / conv, psf_m, mode='same')
u = u / np.percentile(u, 99.5)
u = np.clip(u, 0, 1)
Image.fromarray((255 * (1 - u)).astype(np.uint8)).save(out)
