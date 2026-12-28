"""Cipher 68: QR code drawn with 4 shade levels per module; sample a 33x33 grid and decode level-derived bit planes."""
import os, numpy as np, cv2
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
im = np.array(Image.open(B+'/src/cp4space/img/68_obfuscated-qr-code.png').convert('RGB')).astype(int)
n = 33; x0 = 4; x1 = 171; cell = (x1-x0)/n
lev = {63: 0, 94: 1, 131: 2, 169: 3}
L = np.array([[lev[im[int(x0+(r+.5)*cell), int(x0+(c+.5)*cell)][0]] for c in range(n)] for r in range(n)])
open(B+'/src/ct/68.txt', 'w').write('\n'.join(''.join(map(str, row)) for row in L)+'\n')
def dec(M):
    img = np.kron(1-M, np.ones((10, 10), np.uint8)).astype(np.uint8)*255
    img = np.pad(img, 40, constant_values=255)
    d = cv2.QRCodeDetector(); v, p, _ = d.detectAndDecode(img); return v
for name, M in (('odd', (L % 2)), ('>=1', (L >= 1)), ('>=2', (L >= 2)), ('==1', L == 1), ('==2', L == 2)):
    print(name, repr(dec(M.astype(np.uint8))))
for name, M in (('1or2', (L == 1) | (L == 2)), ('0or3', (L == 0) | (L == 3)), ('2or3', L >= 2), ('0or1', L <= 1), ('0or2', L % 2 == 0)):
    print(name, repr(dec(M.astype(np.uint8))))
