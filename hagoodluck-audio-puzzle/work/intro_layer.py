# Look at the intro layer X = observed - bitmap signal over blank-white bitmap rows (signal known = 0xFF -> -256)
import sys, numpy as np
from scipy.io import wavfile
from collections import Counter
sr, x = wavfile.read(sys.argv[1]); x = x.astype(int)
HDR, STRIDE, END = 62, 400, 21098
# file rows 0..19 are blank white except bytes 398/399 (right border: 0x80, 0x00)
X = []
for r in range(0, 20):
    s0 = HDR + STRIDE*r
    seg = x[s0:s0+STRIDE].copy()
    sig = np.full(STRIDE, -256); sig[398] = -32768; sig[399] = 0
    X.append(seg - sig[:, None])
X = np.concatenate(X)
clipped = (np.abs(x[HDR:HDR+20*STRIDE]) >= 32767)
print('clipped frac', clipped.mean())
for c, nm in [(0,'L'),(1,'R')]:
    v = X[:, c]
    hb = (v >> 8) & 255; lb = v & 255
    print(nm, 'hi-byte entropy', round(-sum(p*np.log2(p) for p in np.bincount(hb,minlength=256)/len(hb) if p>0),2),
          'lo-byte entropy', round(-sum(p*np.log2(p) for p in np.bincount(lb,minlength=256)/len(lb) if p>0),2))
    print('  lag-1 autocorr', np.corrcoef(v[:-1], v[1:])[0,1].round(3))
    print('  |hi-lo| small frac', (np.abs(((v>>8)&255) - (v&255)) <= 3).mean().round(3))
# runs of near-constant samples in the whole intro
L = x[:END, 0]; R = x[:END, 1]
for nm, ch in [('L', L), ('R', R)]:
    d = np.abs(np.diff(ch)) <= 8
    runs = []; i = 0
    while i < len(d):
        if d[i]:
            j = i
            while j < len(d) and d[j]: j += 1
            if j - i >= 6: runs.append((i, j - i + 1, int(ch[i])))
            i = j
        else: i += 1
    print(nm, 'near-constant runs >=7 samples:', len(runs), runs[:15])
