# Raster a letter stream (file of a-z) from a start offset with a row width; save hsv + gray images at a scale.
import sys
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
from matplotlib import cm
R = np.array([ord(c)-97 for c in open(sys.argv[1]).read().strip()])
start, width, scale = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[5])
end = int(sys.argv[6]) if len(sys.argv) > 6 else len(R)
seg = R[start:end]
rows = len(seg)//width
img = seg[:rows*width].reshape(rows, width).astype(float)
g = Image.fromarray((img/25*255).astype(np.uint8)).resize((width*scale, rows*scale), Image.NEAREST)
h = Image.fromarray((cm.hsv(img/26)[:, :, :3]*255).astype(np.uint8)).resize((width*scale, rows*scale), Image.NEAREST)
canvas = Image.new("RGB", (width*scale*2+10, rows*scale), "white")
canvas.paste(h, (0, 0)); canvas.paste(g.convert("RGB"), (width*scale+10, 0))
canvas.save(sys.argv[4]); print(rows, canvas.size)
