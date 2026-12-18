import sys, numpy as np
from scipy.io import wavfile
from collections import Counter
sr, x = wavfile.read(sys.argv[1])
L = x[:,0].astype(int); R = x[:,1].astype(int)
c = Counter(L.tolist())
print('distinct L values', len(c))
print('most common', c.most_common(40))
i0 = int(float(sys.argv[2])*sr); n = int(sys.argv[3])
print('L', L[i0:i0+n].tolist())
print('R', R[i0:i0+n].tolist())
