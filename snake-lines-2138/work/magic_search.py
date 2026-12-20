# Search LSB streams (bright pixels, several orders/bit orders/offsets) for file signatures anywhere
import sys, numpy as np
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
T = int(sys.argv[2])
H, W, _ = X.shape
mask = X.min(2) >= T
SIGS = [b'RIFF', b'WAVE', b'fmt ', b'OggS', b'ID3', b'fLaC', b'\x89PNG', b'PK\x03\x04', b'\x1f\x8b\x08', b'BZh9', b'\xfd7zXZ', b'%PDF', b'GIF8', b'\xff\xd8\xff', b'Salted__', b'http', b'HTTP', b'2138', b'discord', b'BEGIN', b'-----', b'flag', b'FLAG', b'\x00\x00\x00\x18ftyp', b'ftyp', b'Rar!', b'7z\xbc\xaf']
for mode in ('raster', 'bous_abs', 'bous_odd'):
    pts = []
    for y in range(H):
        xs = np.nonzero(mask[y])[0]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        if mode == 'bous_odd' and y % 2 == 0: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    for chs in ('RGB', 'BGR'):
        cols = ['RGB'.index(c) for c in chs]
        bits = (X[ys, xs][:, cols] & 1).reshape(-1)
        for msb in (True, False):
            w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
            for off in range(8):
                b = bits[off:]; n = len(b) // 8 * 8
                by = (b[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8).tobytes()
                for s in SIGS:
                    i = by.find(s)
                    while i >= 0 and i < len(by):
                        bitpos = off + 8 * i
                        print(mode, chs, 'msb' if msb else 'lsb', 'off', off, s, 'at byte', i, 'pixel', pts[bitpos // 3], by[i:i + 24])
                        i = by.find(s, i + 1)
                        if i > 0 and len(s) <= 3: break
