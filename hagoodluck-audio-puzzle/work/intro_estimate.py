# Estimate the overlay X = observed - (BMP header + bitmap) over the first 21098 samples.
# The bitmap bytes under the overlay are taken from the visible picture where known (blank rows),
# the last text line (file rows ~21-52, glyph area) is unknown and treated as white.
import sys, numpy as np, struct
from scipy.io import wavfile
sr, x = wavfile.read(sys.argv[1]); x = x.astype(int)
END = 21098
hdr = b'BM' + struct.pack('<IHHI', 860062, 0, 0, 62) + struct.pack('<IiiHHIIiiII', 40, 3185, 2150, 1, 1, 0, 860000, 0, 0, 0, 0)
hdr = hdr[:54] + bytes([0,0,0,0, 255,255,255,0])
assert len(hdr) == 62
sig = np.full(END, -256)
sig[:62] = np.array([b if b < 128 else b - 256 for b in hdr]) * 256
for r in range((END - 62)//400 + 1):
    s0 = 62 + 400*r
    for bi, val in [(398, -32768), (399, 0)]:
        if s0 + bi < END: sig[s0 + bi] = val
X = x[:END] - sig[:, None]
np.save(sys.argv[2], X)
print('header bytes vs observed (L,R)/256:')
for i in range(62):
    print(i, hdr[i], round(x[i,0]/256,1), round(x[i,1]/256,1), 'X', X[i].tolist())
