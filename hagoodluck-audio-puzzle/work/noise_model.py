# Characterise the noise burst mixed over the first 21098 samples (BMP header + bottom ~52 bitmap rows)
import sys, numpy as np
from scipy.io import wavfile
sr, x = wavfile.read(sys.argv[1])
x = x.astype(float)
HDR = 62; STRIDE = 400
# file rows: row r occupies samples HDR+400r ... ; rows 0..k are the bottom of the picture
end = 21098
print('noise ends at sample', end, '-> covers header +', (end-HDR)/STRIDE, 'bitmap rows')
# rows 0..20 are blank white (0xFF) except the right-hand bar bytes 398,399 -> known signal
known = []
for r in range(0, 20):
    s0 = HDR + STRIDE*r
    known.append(x[s0:s0+396])
known = np.concatenate(known)  # shape (n,2), true signal ~ -256
for c in range(2):
    n = known[:, c] + 256
    print('chan', c, 'noise mean', n.mean().round(1), 'std', n.std().round(1), 'min', n.min(), 'max', n.max(),
          'pct', np.percentile(n, [0.5, 5, 25, 50, 75, 95, 99.5]).round(0))
    h, e = np.histogram(n, bins=16, range=(-33000, 33000))
    print('  hist', h.tolist())
print('corr between channels on known-white', np.corrcoef(known[:,0], known[:,1])[0,1].round(4))
# is the noise mean decaying / time varying?  rms per 2000-sample block
for i in range(0, end, 2000):
    seg = x[i:min(i+2000, end)]
    print(i, seg.std(0).round(0))
