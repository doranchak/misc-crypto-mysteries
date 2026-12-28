"""Make a transparent PNG holding only the coloured star pixels (used by the visualizer to draw paths under the stars)."""
import sys
import numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGB'))
bg = ((a == 0).all(-1)) | ((a == (40, 35, 28)).all(-1))
rgba = np.dstack([a, np.where(bg, 0, 255).astype(np.uint8)])
Image.fromarray(rgba, 'RGBA').save(sys.argv[2], optimize=True)
