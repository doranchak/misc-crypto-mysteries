# Raster the chapter-8 residual (after removing W) with a given row width; cyclic colormap since values are mod 26.
import sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = np.array([ord(c)-97 for c in open(sys.argv[1]).read().strip()])
start, width = int(sys.argv[2]), int(sys.argv[3])
seg = R[start:]
rows = len(seg)//width
img = seg[:rows*width].reshape(rows, width)
fig, axs = plt.subplots(1, 2, figsize=(14, rows*14/width/1.0*0.5+2))
axs[0].imshow(img, cmap='hsv', vmin=0, vmax=26, aspect='auto', interpolation='nearest')
axs[1].imshow(img, cmap='gray', vmin=0, vmax=25, aspect='auto', interpolation='nearest')
plt.tight_layout(); plt.savefig(sys.argv[4], dpi=60)
print(rows)
