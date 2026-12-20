# Render candidate characters at ~13 px in a bold CJK font, outlined, for visual comparison with the image glyphs.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
font_path, size, text, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
idx = int(sys.argv[5]) if len(sys.argv) > 5 else 0
f = ImageFont.truetype(font_path, size, index=idx)
W = size*len(text)+10
im = Image.new("L", (W, size+8), 0)
d = ImageDraw.Draw(im)
d.text((4, 2), text, font=f, fill=255)
m = np.array(im) > 100
# outline style: light 1px border, dark interior
from scipy.ndimage import binary_erosion, binary_dilation
inner = binary_erosion(m)
rgb = np.full(m.shape+(3,), 200, np.uint8)
rgb[m] = (255, 255, 255)
rgb[inner] = (0, 0, 0)
Image.fromarray(rgb).resize((W*10, (size+8)*10), Image.NEAREST).save(out)
