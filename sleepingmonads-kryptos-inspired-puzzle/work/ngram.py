import numpy as np, os
_S = '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/ef335b2c-cc8a-4ff5-a86e-7fd5e4f1e5b6/scratchpad/five.bin'
T = np.fromfile(_S, dtype=np.uint8).astype(np.float64)
def idx(s):
    a = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64) - 65
    return a
def score(s):
    a = idx(s)
    if len(a) < 5: return 0.0
    k = ((((a[:-4]*26 + a[1:-3])*26 + a[2:-2])*26 + a[3:-1])*26 + a[4:])
    return T[k].sum() / len(k)
