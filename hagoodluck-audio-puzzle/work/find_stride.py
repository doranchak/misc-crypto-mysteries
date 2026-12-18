import sys, numpy as np
b = np.fromfile(sys.argv[1], dtype=np.uint8)
start = int(sys.argv[2])
v = b[start:].astype(float)
ind = (v != 255).astype(float); ind -= ind.mean()
n = len(ind)
F = np.fft.rfft(ind, 2*n)
ac = np.fft.irfft(F*np.conj(F))[:5000]
ac /= ac[0]
top = np.argsort(ac[10:])[::-1][:15] + 10
print('top autocorr lags:', [(int(k), round(float(ac[k]),3)) for k in sorted(top)])
# positions of 0x80 bytes and their spacing
p = np.nonzero(b[start:]==0x80)[0]
d = np.diff(p)
from collections import Counter
print('0x80 spacing most common:', Counter(d.tolist()).most_common(10))
