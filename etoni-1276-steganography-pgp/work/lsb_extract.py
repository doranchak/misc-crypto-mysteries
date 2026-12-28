"""LSB extraction: RGB interleaved, row-major, MSB-first bytes (zsteg b1,rgb,lsb,xy)."""
import sys, numpy as np, hashlib
from PIL import Image
a = np.array(Image.open(sys.argv[1]))
bits = (a.reshape(-1,3) & 1).reshape(-1)   # R,G,B per pixel, row-major
nbytes = len(bits)//8
by = np.packbits(bits[:nbytes*8]).tobytes()
print('first 64 bytes repr:', repr(by[:64]))
# find end: look for null run / END marker
end = by.find(b'-----END PGP SIGNATURE-----')
print('END marker at', end)
if len(sys.argv) > 2 and end >= 0:
    msg = by[:end+len(b'-----END PGP SIGNATURE-----')]
    open(sys.argv[2],'wb').write(msg + b'\n')
    print('wrote', len(msg), 'bytes; sha256', hashlib.sha256(msg).hexdigest())
    print('next 16 bytes after message:', by[len(msg):len(msg)+16].hex())
