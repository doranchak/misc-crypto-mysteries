# Look for file signatures / keywords at the start of LSB bitstreams (zsteg-like), plus a planted control.
import os, itertools
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
img = np.array(Image.open(os.path.join(here, '..', 'src', 'c7b0r5oenj7i1.png')).convert('RGBA' if False else 'RGB'))
MAGIC = {b'PK\x03\x04': 'zip', b'\x89PNG': 'png', b'\xff\xd8\xff': 'jpeg', b'%PDF': 'pdf', b'GIF8': 'gif',
         b'\x1f\x8b': 'gzip', b'7z\xbc\xaf': '7z', b'Rar!': 'rar', b'OPENSTEGO': 'openstego', b'BUTTERFLY': 'kw',
         b'butterfly': 'kw', b'E381': 'kw', b'http': 'url', b'Salted__': 'openssl'}
def streams(a):
    for bitset in ([0], [1], [0, 1]):
        for chans in ['R', 'G', 'B', 'RGB', 'BGR']:
            idx = ['RGB'.index(c) for c in chans]
            for order in ['row', 'col']:
                arr = a if order == 'row' else a.transpose(1, 0, 2)
                sub = arr[:, :, idx].reshape(-1)
                bits = np.stack([(sub >> b) & 1 for b in bitset[::-1]], axis=1).reshape(-1).astype(np.uint8)
                for msb in (True, False):
                    n = min(len(bits), 8 * 400000) // 8 * 8
                    b8 = bits[:n].reshape(-1, 8)
                    if not msb: b8 = b8[:, ::-1]
                    yield (bitset, chans, order, msb), np.packbits(b8, axis=1).tobytes()
def scan(a, label):
    hits = 0
    for cfg, bs in streams(a):
        for m, name in MAGIC.items():
            pos = bs.find(m)
            if pos != -1 and (pos < 64 or len(m) >= 4):
                hits += 1
                print(label, 'HIT', name, 'at byte', pos, cfg)
    print(label, 'total hits', hits)
scan(img, 'original')
ctrl = img.copy()
payload = b'PK\x03\x04' + bytes(range(200))
bits = np.unpackbits(np.frombuffer(payload, np.uint8))
f = ctrl.reshape(-1)
f[:len(bits)] = (f[:len(bits)] & 0xFE) | bits
scan(ctrl, 'control(zip header planted RGB row msb)')
