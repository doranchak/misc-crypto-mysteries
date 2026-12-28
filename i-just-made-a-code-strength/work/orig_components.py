"""Connected components of the user-supplied original (1920x1080): bbox, area, fill ratio, class guess."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
a = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
ink = a < 110
lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
objs = ndimage.find_objects(lab)
comps = []
for i, sl in enumerate(objs, 1):
    ys, xs = sl; h = ys.stop - ys.start; w = xs.stop - xs.start
    m = lab[sl] == i; area = int(m.sum())
    comps.append({'id': i, 'x0': xs.start, 'y0': ys.start, 'x1': xs.stop, 'y1': ys.stop, 'w': w, 'h': h,
                  'area': area, 'fill': round(area / (w * h), 3),
                  'cy': round(float(ndimage.center_of_mass(m)[0] + ys.start), 1),
                  'cx': round(float(ndimage.center_of_mass(m)[1] + xs.start), 1)})
json.dump(comps, open(sys.argv[2], 'w'), indent=0)
import collections
small = [c for c in comps if max(c['w'], c['h']) < 40]
big = [c for c in comps if max(c['w'], c['h']) >= 40]
print(len(comps), 'components;', len(big), 'big;', len(small), 'small')
print('small (w,h,area,fill) histogram:')
print(collections.Counter((c['w'], c['h'], round(c['fill'], 1)) for c in small).most_common(40))
