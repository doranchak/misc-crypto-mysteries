# Extract the layer2 payload region under many conventions; scan for file magics / ASCII / base64
import sys, numpy as np, zlib, re
from PIL import Image
X = np.array(Image.open(sys.argv[1])).astype(int)
H, W, _ = X.shape
T = 200
mask = X.min(2) >= T
rows = [np.nonzero(mask[y])[0] for y in range(H)]
first = next(y for y in range(H) if len(rows[y]))
def order(mode):
    pts = []
    for y in range(H):
        xs = rows[y]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        if mode == 'bous_abs_odd' and y % 2 == 0: xs = xs[::-1]
        if mode == 'raster_rl': xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    return pts
MAGICS = {b'\x78\x9c': 'zlib', b'\x78\xda': 'zlib', b'\x78\x01': 'zlib', b'\x1f\x8b': 'gzip', b'PK': 'zip', b'\x89PNG': 'png', b'\xff\xd8\xff': 'jpg', b'Salted__': 'openssl', b'BZh': 'bz2', b'\xfd7zXZ': 'xz', b'7z\xbc\xaf': '7z', b'GIF8': 'gif', b'%PDF': 'pdf', b'\x00\x00': 'len?'}
for mode in ('raster', 'bous_abs', 'bous_abs_odd', 'raster_rl'):
    pts = order(mode)[:2500]
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    for chs in ('RGB', 'BGR', 'R', 'G', 'B'):
        cols = ['RGB'.index(c) for c in chs]
        bits = (X[ys, xs][:, cols] & 1).reshape(-1)
        for msb in (True, False):
            for inv in (0, 1):
                bb = bits ^ inv
                n = len(bb) // 8 * 8
                w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
                by = (bb[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8).tobytes()
                hits = [nm for mg, nm in MAGICS.items() if by.startswith(mg)]
                pr = sum(32 <= c < 127 for c in by[:600]) / 600
                b64 = len(re.match(rb'[A-Za-z0-9+/=]*', by).group())
                z = None
                for wb in (15, -15, 31):
                    try:
                        z = zlib.decompressobj(wb).decompress(by[:800])[:40]; break
                    except Exception: pass
                if hits or pr > 0.5 or b64 > 4 or z:
                    print(mode, chs, 'msb' if msb else 'lsb', 'inv' if inv else '', hits, round(pr, 2), b64, z, by[:16].hex())
print('done')
