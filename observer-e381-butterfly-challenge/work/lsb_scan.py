# Scan bit planes of the post image for hidden data (zsteg-style).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
img = np.array(Image.open(os.path.join(here, '..', 'src', 'c7b0r5oenj7i1.png')).convert('RGB'))
H, W, _ = img.shape
print('size', W, H)
def bits_to_bytes(bits, msb=True):
    n = len(bits) // 8 * 8
    b = bits[:n].reshape(-1, 8)
    if not msb: b = b[:, ::-1]
    return np.packbits(b, axis=1).flatten().tobytes()
def printable_ratio(bs):
    a = np.frombuffer(bs, dtype=np.uint8)
    return np.mean(((a >= 32) & (a < 127)) | (a == 10) | (a == 13))
res = []
for bit in range(3):
    for chans in ['R','G','B','RGB','BGR']:
        idx = ['RGB'.index(c) for c in chans]
        for order in ['row','col']:
            arr = img if order == 'row' else img.transpose(1,0,2)
            bits = ((arr[:, :, idx] >> bit) & 1).reshape(-1).astype(np.uint8)
            for msb in (True, False):
                bs = bits_to_bytes(bits, msb)
                head = bs[:64]
                pr = printable_ratio(bs[:2000])
                res.append((pr, bit, chans, order, msb, head))
res.sort(key=lambda r: -r[0])
for r in res[:12]:
    print('%.3f bit%d %s %s %s %r' % (r[0], r[1], r[2], r[3], 'msb' if r[4] else 'lsb', r[5][:40]))
# LSB stats
for c in range(3):
    l = img[:, :, c] & 1
    print('chan', c, 'lsb mean %.4f' % l.mean())
