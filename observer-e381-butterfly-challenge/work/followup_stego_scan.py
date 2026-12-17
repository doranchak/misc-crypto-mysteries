# Follow-up post r/ciphers 1ym8rzb ("Butterfly" / "You"), image src/evpggjjx3x7i1.png.
# zsteg-style scan of the post image: printable ratio and file signatures / keywords in
# bit 0, 1, 2 and 0+1 of R, G, B, RGB, BGR, row/column order, MSB/LSB first; plus a planted control.
import sys, os
import numpy as np
from PIL import Image
img = np.array(Image.open((sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'evpggjjx3x7i1.png'))).convert('RGB'))
H, W, _ = img.shape
print('size', W, H)
MAGIC = {b'PK\x03\x04': 'zip', b'\x89PNG': 'png', b'\xff\xd8\xff': 'jpeg', b'%PDF': 'pdf', b'GIF8': 'gif',
         b'\x1f\x8b\x08': 'gzip', b'7z\xbc\xaf': '7z', b'Rar!': 'rar', b'OPENSTEGO': 'openstego', b'BUTTERFLY': 'kw',
         b'utterfly': 'kw', b'E381': 'kw', b'COCOON': 'kw', b'ocoon': 'kw', b'S385': 'kw', b'http': 'url',
         b'Salted__': 'openssl', b'You': 'kw', b'Observer': 'kw', b'seal': 'kw'}
def streams(a):
    for bitset in ([0], [1], [2], [0, 1]):
        for chans in ['R', 'G', 'B', 'RGB', 'BGR']:
            idx = ['RGB'.index(c) for c in chans]
            for order in ['row', 'col']:
                arr = a if order == 'row' else a.transpose(1, 0, 2)
                sub = arr[:, :, idx].reshape(-1)
                bits = np.stack([(sub >> b) & 1 for b in bitset[::-1]], axis=1).reshape(-1).astype(np.uint8)
                for msb in (True, False):
                    n = len(bits) // 8 * 8
                    b8 = bits[:n].reshape(-1, 8)
                    if not msb: b8 = b8[:, ::-1]
                    yield (tuple(bitset), chans, order, 'msb' if msb else 'lsb'), np.packbits(b8, axis=1).tobytes()
def pr(bs):
    a = np.frombuffer(bs, dtype=np.uint8)
    return float(np.mean(((a >= 32) & (a < 127)) | (a == 10) | (a == 13)))
def scan(a, label, verbose=True):
    hits, best = 0, []
    for cfg, bs in streams(a):
        best.append((pr(bs[:2000]), cfg, bs[:24]))
        for m, name in MAGIC.items():
            pos = bs.find(m)
            if pos != -1 and (pos < 64 or len(m) >= 5):
                hits += 1
                print(label, 'HIT', name, m, 'at byte', pos, cfg)
    best.sort(key=lambda r: -r[0])
    if verbose:
        for r in best[:8]: print(label, 'printable %.3f' % r[0], r[1], r[2].hex())
    print(label, 'layouts', len(best), 'signature/keyword hits (pos<64, or anywhere for >=5-byte keys):', hits)
scan(img, 'original')
ctrl = img.copy()
payload = b'PK\x03\x04' + b'COCOON ' * 30
bits = np.unpackbits(np.frombuffer(payload, np.uint8))
f = ctrl.reshape(-1)
f[:len(bits)] = (f[:len(bits)] & 0xFE) | bits
scan(ctrl, 'control', verbose=False)
for c in range(3):
    print('chan', 'RGB'[c], 'lsb mean %.4f' % (img[:, :, c] & 1).mean())
