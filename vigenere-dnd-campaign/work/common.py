import numpy as np, os
D=os.path.dirname(os.path.abspath(__file__))
Q=np.load(os.path.join(D,'quad_en.npy'))
CT=''.join(l.strip() for l in open(os.path.join(D,'..','ct.txt')))
A=np.frombuffer(CT.encode(),dtype=np.uint8).astype(np.int64)-65
def qs(a):
    a=np.asarray(a)
    if len(a)<4: return 0.0
    k=((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    return float(Q[k].mean())
def dec(c,k,phase=0):
    return ''.join(chr((ord(x)-ord(k[(i+phase)%len(k)]))%26+65) for i,x in enumerate(c))
def enc(p,k,phase=0):
    return ''.join(chr((ord(x)+ord(k[(i+phase)%len(k)])-130)%26+65) for i,x in enumerate(p))
def toidx(s): return np.frombuffer(s.encode(),dtype=np.uint8).astype(np.int64)-65
import gzip
FIVE_GZ=os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz')
_F5_CACHE=os.path.join(D,'five.bin')   # unpacked copy (11.9 MB, not committed)
if not os.path.exists(_F5_CACHE) and os.path.exists(FIVE_GZ):
    open(_F5_CACHE,'wb').write(gzip.open(FIVE_GZ).read())
F5=np.fromfile(_F5_CACHE,dtype=np.uint8).astype(np.float32) if os.path.exists(_F5_CACHE) else None
def fs(a):
    a=np.asarray(a)
    if len(a)<5: return 0.0
    k=(((a[:-4]*26+a[1:-3])*26+a[2:-2])*26+a[3:-1])*26+a[4:]
    return float(F5[k].mean())
