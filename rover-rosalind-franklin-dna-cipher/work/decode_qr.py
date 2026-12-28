"""Stage 1: read the dotted QR code hidden in the ROVER picture (u/anon00f, r/codes 1ce851u).

The 1270x1270 image is a 125x125-module QR code (version 27) drawn as small
black/white dots on a 10-px pitch with a 10-px border; only the three finder
patterns are drawn as solid squares.  We sample the centre of every module,
rebuild a clean QR image and decode it with OpenCV's QRCodeDetectorAruco
(the plain QRCodeDetector fails on this large version).

Run:  /opt/homebrew/bin/python3.11 -I work/decode_qr.py
"""
import json, os
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'src', 'rover-7k69758vyywc1.jpg')
N, PITCH, OFF = 125, 10, 15          # modules, px per module, centre of module 0

g = cv2.imread(SRC, cv2.IMREAD_GRAYSCALE).astype(float)
vals = np.array([[g[OFF + PITCH*r - 1:OFF + PITCH*r + 2, OFF + PITCH*c - 1:OFF + PITCH*c + 2].mean()
                  for c in range(N)] for r in range(N)])
mods = (vals < 128).astype(np.uint8)
gap = (vals[(vals > 64) & (vals < 176)]).size
print('modules sampled: %d dark, %d light, ambiguous samples (64..176): %d' % (mods.sum(), mods.size - mods.sum(), gap))

# sanity: timing patterns + an alignment pattern
assert ''.join(map(str, mods[6, 8:117])) == ('10' * 55)[:109]
assert ''.join(map(str, mods[8:117, 6])) == ('10' * 55)[:109]

# format information (top-left copy), unmask with 101010000010010
fbits = [mods[8, c] for c in (0, 1, 2, 3, 4, 5, 7, 8)] + [mods[r, 8] for r in (7, 5, 4, 3, 2, 1, 0)]
fmt = int(''.join(map(str, fbits)), 2) ^ 0b101010000010010
ec = {0b01: 'L', 0b00: 'M', 0b11: 'Q', 0b10: 'H'}[fmt >> 13]
mask = (fmt >> 10) & 7
print('version 27 (125x125), error-correction level %s, mask pattern %d' % (ec, mask))

S = 6
img = np.full(((N + 8) * S, (N + 8) * S), 255, np.uint8)
for r in range(N):
    for c in range(N):
        if mods[r, c]:
            img[(r + 4) * S:(r + 5) * S, (c + 4) * S:(c + 5) * S] = 0
cv2.imwrite(os.path.join(ROOT, 'img', 'qr_clean.png'), img)
text = cv2.QRCodeDetectorAruco().detectAndDecode(img)[0]
assert text, 'decode failed'
print('decoded %d chars, %d groups' % (len(text), len(text.split())))
print(text)
with open(os.path.join(ROOT, 'results', 'qr_text.txt'), 'w') as f:
    f.write(text + '\n')
with open(os.path.join(ROOT, 'results', 'qr_modules.json'), 'w') as f:
    json.dump({'version': 27, 'size': N, 'ec_level': ec, 'mask': mask,
               'rows': [''.join(map(str, row)) for row in mods]}, f)
