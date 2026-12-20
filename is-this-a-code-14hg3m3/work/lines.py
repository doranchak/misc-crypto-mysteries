# Estimate text-line centres per x-segment from ink row profiles
import sys, json
import numpy as np
from PIL import Image
from scipy.signal import find_peaks
im = Image.open(sys.argv[1])
a = np.asarray(im).astype(int)
ink = (a[:, :, 0] < 110) & (a[:, :, 2] - a[:, :, 1] > 15)
segs = [(430, 1080), (1030, 1680), (1630, 2280), (2230, 2900)]
out = {}
for x0, x1 in segs:
    prof = ink[:, x0:x1].sum(1).astype(float)
    p = np.convolve(prof, np.ones(31) / 31, 'same')
    pk, _ = find_peaks(p, distance=95, prominence=8)
    pk = [int(v) for v in pk if 420 < v < 3990]
    out[f"{x0}-{x1}"] = pk
    print(x0, x1, len(pk), pk)
json.dump(out, open(sys.argv[2], 'w'))
