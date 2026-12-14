"""List connected components of the Schmeh scan, grouped into text lines.
Usage: python -I components.py <image> <out.json>"""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

im = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
ink = im < 110
lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
objs = ndimage.find_objects(lab)
comps = []
for i, sl in enumerate(objs):
    ys, xs = sl
    area = int((lab[sl] == i + 1).sum())
    if area < 6:
        continue
    comps.append(dict(id=i + 1, x0=xs.start, x1=xs.stop, y0=ys.start, y1=ys.stop, area=area))
comps.sort(key=lambda c: (c['y0'] + c['y1']) / 2)
json.dump(comps, open(sys.argv[2], 'w'), indent=0)
print(len(comps))
for c in comps:
    print(c['id'], c['x0'], c['y0'], c['x1'], c['y1'], c['area'])
