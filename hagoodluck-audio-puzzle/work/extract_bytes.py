# Recover the 8-bit values hidden in the 16-bit samples: high byte = round(sample/256) (dither noise is only a few LSB)
import sys, numpy as np
from scipy.io import wavfile
sr, x = wavfile.read(sys.argv[1])
out = sys.argv[2]
for ci, name in [(0,'L'),(1,'R')]:
    s = x[:,ci].astype(int)
    hb = np.round(s/256.0).astype(int)
    hb = np.clip(hb, -128, 127)
    resid = s - hb*256
    print(name, 'residual (dither) min/max/std', resid.min(), resid.max(), resid.std().round(2))
    b = (hb & 0xFF).astype(np.uint8)
    b.tofile(f'{out}_{name}.bin')
L = np.fromfile(f'{out}_L.bin', dtype=np.uint8); R = np.fromfile(f'{out}_R.bin', dtype=np.uint8)
neq = np.nonzero(L!=R)[0]
print('bytes differing L vs R:', len(neq), 'first', neq[:5], 'last', neq[-5:], 'as time', neq[-1]/sr if len(neq) else None)
from collections import Counter
c = Counter(L[30000:].tolist())
print('byte histogram after intro:', [(hex(k),v) for k,v in c.most_common(30)])
print('first 64 bytes L', L[:64].tobytes().hex())
print('first 64 bytes R', R[:64].tobytes().hex())
