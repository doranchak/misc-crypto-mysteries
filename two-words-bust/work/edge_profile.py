"""Extract the silhouette of the bust: bottom edge y(x), left/right edges x(y), with sub-pixel
estimates from the anti-aliased boundary (fraction of 'white' in each boundary pixel)."""
import sys, json
import numpy as np
from PIL import Image

src = sys.argv[1] if len(sys.argv) > 1 else 'src/two-words-bust.png'
a = np.array(Image.open(src).convert('RGB')).astype(float)
g = a.mean(2)
BG = g[0, 0]
# fill level: typical bust grey near the bottom edge
FG = np.median(g[1000:1040, 400:800])
cov = np.clip((g - BG) / (FG - BG), 0, 1)   # coverage estimate 0..1
H, W = g.shape

bottom = {}
for x in range(W):
    col = cov[:, x]
    idx = np.nonzero(col > 0.5)[0]
    if len(idx) == 0:
        continue
    yl = idx.max()
    # sub-pixel: sum coverage below the last solid pixel run
    ys = yl + 1 + col[yl + 1:yl + 4].sum() - 0.5
    bottom[x] = round(float(ys), 2)

left, right = {}, {}
for y in range(H):
    row = cov[y]
    idx = np.nonzero(row > 0.5)[0]
    if len(idx) == 0:
        continue
    left[y] = int(idx.min()); right[y] = int(idx.max())

out = dict(BG=float(BG), FG=float(FG), bottom=bottom, left=left, right=right)
json.dump(out, open('results/silhouette.json', 'w'))
xs = sorted(bottom)
print('BG', BG, 'FG', FG, 'x range', xs[0], xs[-1])
for x in range(xs[0], xs[-1] + 1, 5):
    print(x, bottom[x])
