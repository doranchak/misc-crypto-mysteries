# Porta cipher with dictionary keys on all parts; scores+keys only
import sys; sys.path.insert(0,'.')
from common import *
import numpy as np
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
words=set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha())
words|=set(l.split()[0].upper() for l in open('count_1w_top50k.txt') if l.split()[0].isalpha())
words=sorted(w for w in words if 2<=len(w)<=20)
# porta table: key pair index g=k//2 ; for c<13: p=(c+g)%13+13 ; else p=(c-13-g)%13
T=np.zeros((13,26),dtype=np.int64)
for g in range(13):
    for c in range(26):
        T[g,c]=((c+g)%13)+13 if c<13 else (c-13-g)%13
for pi in range(3):
    c=toidx(P[pi]); n=len(c); res=[]
    for w in words:
        g=np.resize(toidx(w)//2,n); p=T[g,c]
        res.append((qs(p),w))
    res.sort(reverse=True); print(pi+1,[(round(s,3),w) for s,w in res[:6]],flush=True)
