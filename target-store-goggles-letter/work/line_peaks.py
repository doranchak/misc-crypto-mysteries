# Locate the x-height band of each handwritten line (ink-row profile peaks) -> line boxes for the visualizer
import sys, json
import numpy as np
from PIL import Image
from scipy.signal import find_peaks
from scipy.ndimage import uniform_filter1d
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
H, W, _ = im.shape
ink = (im.max(axis=2) < 95)
ink[:, :440] = False
ink[:, 2900:] = False
prof = uniform_filter1d(ink.sum(axis=1).astype(float), 31)
pk, pr = find_peaks(prof, distance=95, height=150)
boxes = []
for y in pk:
    y0, y1 = int(y - 105), int(y + 40)
    cols = np.where(ink[y - 20:y + 20].sum(axis=0) > 5)[0]
    boxes.append([int(cols.min()) - 20, y0, int(cols.max()) + 20, y1])
json.dump(dict(size=[W, H], boxes=boxes), open(sys.argv[2], 'w'))
print(len(boxes))
for b in boxes: print(b)
