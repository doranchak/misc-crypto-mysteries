# Build compact data for the HTML visualizer / live extractor.
#   python3.11 -I make_viz_data.py <zip png> <layer2 png> <out json>
import sys, json, numpy as np
from PIL import Image
Z = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
L = np.array(Image.open(sys.argv[2]).convert('RGB')).astype(int)
KEY = b'WHITE202OX'
def path(X, order, y0=0, y1=None):
    H = X.shape[0]; m = X.min(2) >= 202; pts = []
    for y in range(y0, y1 or H):
        r = np.nonzero(m[y])[0]
        if order == 'boustro' and y % 2 == 1: r = r[::-1]
        pts.extend((y, int(x)) for x in r)
    return pts
def bits_of(X, pts):
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    return (X[ys, xs][:, [2, 1, 0]] & 1).reshape(-1)
def tobytes(b):
    n = len(b) // 8 * 8
    return (b[:n].reshape(-1, 8) * (1 << np.arange(7, -1, -1))).sum(1).astype(np.uint8).tobytes()
out = {}
# layer 2
p2 = path(L, 'boustro', 0, 112)[:1571]
b2 = tobytes(bits_of(L, p2))[:589]
n = int.from_bytes(b2[:2], 'big'); ct = b2[2:2 + n]
pt = bytes(c ^ KEY[i % 10] for i, c in enumerate(ct))
chars = []; i = 0
while i < len(pt):
    c = pt[i]; ln = 1 if c < 0x80 else 2 if c < 0xe0 else 3 if c < 0xf0 else 4
    chars.append([pt[i:i + ln].decode('utf-8'), 2 + i, ln]); i += ln
out['l2'] = {'path': p2, 'chars': chars, 'header': [0, 2], 'ct': b2.hex()}
# layer 1
p1 = path(Z, 'raster', 0, 290)
by = tobytes(bits_of(Z, p1)); end = by.index(b'\x00')
p1 = p1[:-(-8 * (end + 1) // 3)]
chars = []; i = 0
while i < end:
    c = by[i]; ln = 1 if c < 0x80 else 2 if c < 0xe0 else 3
    chars.append([by[i:i + ln].decode('utf-8'), i, ln]); i += ln
out['l1'] = {'path': p1, 'chars': chars}
# live extractor data: layer-2 image, rows 69..112, pixels with min >= 196: [y, x, min, lsbR, lsbG, lsbB]
m = L.min(2) >= 196; ex = []
for y in range(69, 113):
    for x in np.nonzero(m[y])[0]:
        v = L[y, x]; ex.append([y, int(x), int(v.min()), int(v[0] & 1), int(v[1] & 1), int(v[2] & 1)])
out['ex'] = ex
# compact: paths as flat lists
for k in ('l1', 'l2'): out[k]['path'] = [c for p in out[k]['path'] for c in p]
out['ex'] = [c for p in ex for c in p]
json.dump(out, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('l2 chars', len(out['l2']['chars']), 'l1 chars', len(out['l1']['chars']), 'ex px', len(ex))
