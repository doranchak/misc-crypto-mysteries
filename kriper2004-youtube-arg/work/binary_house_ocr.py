"""OCR the 64x22 grid of 0/1 digits in the binary-house scene (1:11-1:16) and decode it as UTF-8.
Input: a .npy max-brightness image (720x1280) built from the static frames."""
import sys
import numpy as np
from sklearn.cluster import KMeans
mx = np.load(sys.argv[1])
H, W = mx.shape
ncol, nrow = 64, 22
cw, rh = W / ncol, H / nrow
feats = []
for r in range(nrow):
    for c in range(ncol):
        y0 = int(round(r*rh)) + 3; x0 = int(round(c*cw)) + 1
        cell = mx[y0:y0+26, x0:x0+18]
        cell = cell - cell.min()
        cell = cell / (cell.max() + 1e-6)
        # features: column-profile (glyph width) and row profile
        cp = cell.mean(0); rp = cell.mean(1)
        feats.append(np.concatenate([cp, rp]))
F = np.array(feats)
km = KMeans(2, n_init=10, random_state=0).fit(F)
lab = km.labels_
# decide which cluster is '1': a '1' has its ink concentrated in the middle columns
cent = km.cluster_centers_[:, :F.shape[1]//2 + 0]
w = F.shape[1]
colw = 18
mid = slice(colw//2 - 2, colw//2 + 2)
def edge_mass(k):
    cp = km.cluster_centers_[k][:colw]
    return cp[:3].mean() + cp[-3:].mean()
one = 0 if edge_mass(0) < edge_mass(1) else 1
bits = ''.join('1' if l == one else '0' for l in lab)
rows = [bits[i*ncol:(i+1)*ncol] for i in range(nrow)]
dist = km.transform(F); margin = np.abs(dist[:, 0] - dist[:, 1])
print('\n'.join(rows))
print('lowest-margin cells:', sorted(zip(margin.round(3), range(len(margin))))[:8])
by = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits) - len(bits) % 8, 8))
print(by.decode('utf-8', errors='replace'))
