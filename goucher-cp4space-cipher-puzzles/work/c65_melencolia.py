"""Cipher 65 (Melencolia): a QR code hidden in Durer's magic square.

The post's image (src/wayback/65_melencolia.png, 1152x1455) is Wikimedia Commons'
'File:Melencolia I (Durero).jpg' (same size, https://commons.wikimedia.org/wiki/File:Melencolia_I_(Durero).jpg)
with the magic-square area lightened/darkened in 5-px blocks.  Only the (greyscale, lossless)
crop x 880-1080, y 200-400 of the Commons file is kept, as src/ref/65_durero_magic_square_crop.png.  Subtracting the original leaves a
33x33 QR code (version 4) with its top-left module at pixel (898, 214).  It reads:
'What is the archaic name for the cuberoot of a girl who went off with Zaphod?'
Trillian -> trillion = 10^12; its cube root 10^4 = ten thousand, archaically a MYRIAD.
"""
import os
import numpy as np, cv2
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
L = lambda p: np.array(Image.open(B + p).convert('L')).astype(float)
d = L('/src/wayback/65_melencolia.png')[200:400, 880:1080] - L('/src/ref/65_durero_magic_square_crop.png')
n, x0, y0 = 33, 898 - 880, 214 - 200
M = np.array([[d[y0 + 5 * r + 1:y0 + 5 * r + 4, x0 + 5 * c + 1:x0 + 5 * c + 4].mean() for c in range(n)] for r in range(n)])
img = np.full((n + 8, n + 8), 255, np.uint8)
img[4:-4, 4:-4] = np.where(M < 0, 0, 255)
big = cv2.resize(img, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)
cv2.imwrite(B + '/img/65_qr.png', big)
text = cv2.QRCodeDetector().detectAndDecode(big)[0]
out = text + '\nTrillian -> trillion = 10^12; cube root = 10^4 = ten thousand = MYRIAD (archaic)\n'
print(out)
open(B + '/results/65_plain.txt', 'w').write(out)
