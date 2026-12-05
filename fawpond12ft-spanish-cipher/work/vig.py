import sys;sys.path.insert(0,'.')
import lm, numpy as np, random
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct])
n=len(C)
def dec(key,mode):
    K=np.array([key[i%len(key)] for i in range(n)])
    if mode=='vig': return (C-K)%26
    if mode=='beau': return (K-C)%26
    if mode=='var': return (C+K)%26
def solve(p,mode,restarts=8):
    best=(-1e9,None)
    for r in range(restarts):
        key=[random.randrange(26) for _ in range(p)]
        s=lm.score_arr(dec(key,mode))
        improved=True
        while improved:
            improved=False
            for i in range(p):
                for v in range(26):
                    if v==key[i]: continue
                    k2=key[:];k2[i]=v
                    s2=lm.score_arr(dec(k2,mode))
                    if s2>s: s,key,improved=s2,k2,True
        if s>best[0]: best=(s,key)
    return best
random.seed(1)
res=[]
for mode in ['vig','beau','var']:
    for p in range(1,41):
        s,k=solve(p,mode,6 if p<20 else 4)
        res.append((s/(n-3),mode,p,''.join(chr(65+x) for x in k)))
        print(round(s/(n-3),3),mode,p,''.join(chr(65+x) for x in k),flush=True)
res.sort(reverse=True)
print('TOP');[print(r) for r in res[:10]]
