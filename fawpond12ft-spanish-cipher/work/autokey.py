import sys;sys.path.insert(0,'.')
import lm, numpy as np, random
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=[ord(c)-65 for c in ct]; n=len(C)
def dec(key,mode):
    L=len(key);P=[0]*n
    for i in range(n):
        k = key[i] if i<L else (P[i-L] if mode[0]=='p' else C[i-L])
        m=mode[1:]
        if m=='vig': P[i]=(C[i]-k)%26
        elif m=='beau': P[i]=(k-C[i])%26
        else: P[i]=(C[i]+k)%26
    return P
def solve(L,mode,restarts=6):
    best=(-1e9,None)
    for r in range(restarts):
        key=[random.randrange(26) for _ in range(L)]
        s=lm.score_arr(dec(key,mode));imp=True
        while imp:
            imp=False
            for i in range(L):
                for v in range(26):
                    if v==key[i]:continue
                    k2=key[:];k2[i]=v;s2=lm.score_arr(dec(k2,mode))
                    if s2>s:s,key,imp=s2,k2,True
        if s>best[0]:best=(s,key)
    return best
random.seed(2);res=[]
for mode in ['pvig','pbeau','pvar','cvig','cbeau','cvar']:
    for L in range(1,26):
        s,k=solve(L,mode, 6 if mode[0]=='p' else 2)
        res.append((round(s/(n-3),3),mode,L,''.join(chr(65+x) for x in k)))
res.sort(reverse=True)
for r in res[:12]: print(r)
