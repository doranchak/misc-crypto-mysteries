"""Container + pixel-level checks on the clipboard copy of the bust image."""
import sys, struct, zlib
import numpy as np
from PIL import Image
from scipy import ndimage

src = 'src/two-words-bust.png'
raw = open(src, 'rb').read()
print('file bytes', len(raw))
# PNG chunks
p = 8; chunks = []
while p < len(raw):
    ln = struct.unpack('>I', raw[p:p+4])[0]; typ = raw[p+4:p+8].decode('latin1')
    chunks.append((typ, ln)); p += 12 + ln
    if typ == 'IEND': break
print('chunks', [(t, l) for t, l in chunks if t != 'IDAT'], 'IDAT count', sum(1 for t, _ in chunks if t == 'IDAT'))
print('bytes after IEND', len(raw) - p)

a = np.array(Image.open(src).convert('RGB')).astype(int)
H, W, _ = a.shape
bg = np.array([17, 22, 28])
d = np.abs(a - bg).sum(2)
print('background exact (17,22,28):', round((d == 0).mean(), 4))
mask = d > 60
fill = ndimage.binary_fill_holes(ndimage.binary_closing(mask, iterations=2))
outside = ~ndimage.binary_dilation(fill, iterations=4)
odd = outside & (d > 0)
lab, n = ndimage.label(odd)
print('off-background pixels away from the bust:', int(odd.sum()), 'in', n, 'clusters')
if odd.sum():
    vals = a[odd]
    print('  their colours (unique, up to 10):', np.unique(vals, axis=0)[:10].tolist())
    ys, xs = np.nonzero(odd); print('  bbox', xs.min(), xs.max(), ys.min(), ys.max())
# background value statistics
bgvals = a[outside]
u, c = np.unique(bgvals, axis=0, return_counts=True)
order = np.argsort(-c)
print('top background colours', [(u[i].tolist(), int(c[i])) for i in order[:6]])
# channel relations in the bust (grey material?)
inside = ndimage.binary_erosion(fill, iterations=3)
v = a[inside]
print('inside pixels', len(v), 'mean RGB', v.mean(0).round(2).tolist())
print('R-G mean/std', (v[:,0]-v[:,1]).mean().round(2), (v[:,0]-v[:,1]).std().round(2), ' G-B', (v[:,1]-v[:,2]).mean().round(2), (v[:,1]-v[:,2]).std().round(2))
# LSB stats inside
for ch in range(3):
    l = v[:, ch] & 1
    print('ch', 'RGB'[ch], 'LSB mean inside', l.mean().round(4))
# pairs-of-values chi-square on grey histogram inside
for ch in range(3):
    h = np.bincount(v[:, ch], minlength=256).astype(float)
    chi = 0; dof = 0
    for k in range(0, 256, 2):
        e = (h[k] + h[k+1]) / 2
        if e > 5:
            chi += (h[k] - e) ** 2 / e; dof += 1
    print('ch', 'RGB'[ch], 'pairs-of-values chi2', round(chi, 1), 'dof', dof)
np.save('results/_mask.npy', fill)
