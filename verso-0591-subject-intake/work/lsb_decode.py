# Stage 0: LSB steganography in the post image (RGB, row-major, MSB-first; 32-bit big-endian length prefix)
# usage: python3 -I lsb_decode.py <png>
import sys, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGB'))
bits = (a & 1).reshape(-1)
by = np.packbits(bits[:len(bits) // 8 * 8]).tobytes()
n = int.from_bytes(by[:4], 'big')
print('length prefix:', n)
print(by[4:4 + n].decode('utf-8'))
