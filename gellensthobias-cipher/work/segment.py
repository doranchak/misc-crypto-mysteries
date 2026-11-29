"""Segment the notebook page into ink components grouped into words per line."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import json, sys

SRC = '/Users/doranchak/projects/github/misc-crypto-mysteries/gellensthobias-cipher/original.png'
im = np.array(Image.open(SRC).convert('RGB')).astype(float)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
g = im.min(axis=2)
# restrict to notebook text area
X0, X1, Y0, Y1 = 230, 2000, 420, 3900
reg = g[Y0:Y1, X0:X1]
bluish = (B - R)[Y0:Y1, X0:X1]
bg = ndi.uniform_filter(reg, 81)
ink = (reg < bg * 0.80) & (bluish < 14)
ink = ndi.binary_opening(ink, np.ones((3, 3)))
lab, n = ndi.label(ink, np.ones((3, 3)))
objs = ndi.find_objects(lab)
sizes = ndi.sum(ink, lab, range(1, n + 1))
comps = []
for i, sl in enumerate(objs):
    if sizes[i] < 60:
        continue
    y0, y1 = sl[0].start + Y0, sl[0].stop + Y0
    x0, x1 = sl[1].start + X0, sl[1].stop + X0
    comps.append(dict(x0=x0, x1=x1, y0=y0, y1=y1, size=int(sizes[i]), cy=(y0 + y1) / 2))
print(len(comps), 'components')
json.dump(comps, open(sys.argv[1], 'w'))
