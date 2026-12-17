"""Group 10-fps frames into runs of near-identical frames; print run start/end times."""
import sys, glob, os
import numpy as np
from PIL import Image
d = sys.argv[1]
files = sorted(glob.glob(os.path.join(d, 'f_*.jpg')))
prev = None
runs = []
for i, f in enumerate(files):
    a = np.asarray(Image.open(f).convert('L').resize((160, 90)), dtype=np.float32)
    if prev is None or np.mean(np.abs(a - prev)) > float(sys.argv[2] if len(sys.argv) > 2 else 6):
        runs.append([i, i])
    else:
        runs[-1][1] = i
    prev = a
for s, e in runs:
    print(f"{s/10:6.1f}-{(e+1)/10:6.1f}  frames {s+1}-{e+1}")
