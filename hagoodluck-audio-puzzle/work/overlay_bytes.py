# Treat the overlay X (observed minus BMP signal) as a raw file imported as 16-bit little-endian stereo PCM
# and write its approximate byte stream (each byte may be off by a few units because of the +-2 LSB noise).
import sys, numpy as np
X = np.load(sys.argv[1])            # shape (21098, 2), ints
Xc = np.clip(X, -32768, 32767)
b = np.zeros((len(X), 4), dtype=np.uint8)
for c in range(2):
    v = Xc[:, c] & 0xFFFF
    b[:, 2*c] = v & 255
    b[:, 2*c+1] = v >> 8
raw = b.reshape(-1).tobytes()
open(sys.argv[2], 'wb').write(raw)
print('bytes', len(raw))
print('first 48 bytes:', raw[:48].hex(' '))
# look for JPEG markers allowing +-3 error on each byte: FF xx where xx in marker set
import re
def near(a, t, tol=3): return abs(int(a) - t) <= tol or abs(int(a) - t) >= 256 - tol
marks = {0xD8:'SOI',0xE0:'APP0',0xE1:'APP1',0xDB:'DQT',0xC0:'SOF0',0xC2:'SOF2',0xC4:'DHT',0xDA:'SOS',0xD9:'EOI',0xDD:'DRI',0xFE:'COM'}
hits = []
arr = np.frombuffer(raw, dtype=np.uint8)
for i in range(len(arr) - 1):
    if arr[i] == 0xFF and arr[i+1] in marks:
        hits.append((i, marks[arr[i+1]]))
print('exact FF-marker hits (first 40):', hits[:40])
print('ascii runs:', [m.group().decode() for m in re.finditer(rb'[ -~]{5,}', raw)][:30])
