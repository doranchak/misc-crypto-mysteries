# Render the recovered byte stream as a 1-bit-per-pixel bitmap (MSB first), stride in bytes
import sys, numpy as np
from PIL import Image
b = np.fromfile(sys.argv[1], dtype=np.uint8)
stride = int(sys.argv[2]); offset = int(sys.argv[3]); out = sys.argv[4]
flip = len(sys.argv) > 5 and sys.argv[5] == 'flip'
v = b[offset:]
rows = len(v)//stride
v = v[:rows*stride].reshape(rows, stride)
bits = np.unpackbits(v, axis=1)  # 1 = white (0xFF background)
img = (bits*255).astype(np.uint8)
if flip: img = img[::-1]
Image.fromarray(img).save(out)
print('image', img.shape)
