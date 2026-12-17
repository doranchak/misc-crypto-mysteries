# hill-climb periodic Vigenere/Beaufort/variant key for each part; print scores+keys only
import sys, random; sys.path.insert(0,'.')
from common import *
import numpy as np
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
def dec(c,key,mode):
    n=len(c); k=np.resize(key,n)
    if mode=='vig': return (c-k)%26
    if mode=='beau': return (k-c)%26
    return (c+k)%26
def solve(c,per,mode,restarts=30):
    best=(-99,None)
    for r in range(restarts):
        key=np.random.randint(0,26,per)
        s=qs(dec(c,key,mode))
        improved=True
        while improved:
            improved=False
            for i in range(per):
                for v in range(26):
                    if v==key[i]: continue
                    old=key[i]; key[i]=v
                    s2=qs(dec(c,key,mode))
                    if s2>s: s=s2; improved=True
                    else: key[i]=old
        if s>best[0]: best=(s,key.copy())
    return best
np.random.seed(1)
which=[int(x) for x in sys.argv[1:]] or [0,1,2]
for pi in which:
    ct=P[pi] if pi<3 else ''.join(P)
    for rev in (0,1):
        c=toidx(ct[::-1] if rev else ct)
        # null control: shuffled
        for per in range(1,13):
            for mode in ('vig','beau'):
                s,key=solve(c,per,mode)
                sh=c.copy(); np.random.shuffle(sh)
                sn,_=solve(sh,per,mode,10)
                print(pi+1,'rev' if rev else 'fwd',per,mode,round(s,3),'null',round(sn,3),''.join(chr(x+65) for x in key))
