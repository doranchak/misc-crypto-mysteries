import sys; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
import numpy as np
from math import gcd
from score import CT
Q=np.load('/private/tmp/claude-501/s/845569979731/scratchpad/work/quadgrams_en.npy').ravel()
G=np.array([list(r) for r in open('/private/tmp/claude-501/s/845569979731/scratchpad/work/ct.txt').read().split()])
def to_int(s): return (np.frombuffer(''.join(s).upper().encode(),dtype=np.uint8)-65).astype(np.int64)
def scores(texts):
    idx=((texts[:,:-3]*26+texts[:,1:-2])*26+texts[:,2:-1])*26+texts[:,3:]
    return Q[idx].mean(axis=1)
def perms_for(H,W):
    n=H*W; P=[];names=[]
    def add(o,name):
        o=np.array(o); inv=np.empty(n,int); inv[o]=np.arange(n)
        P.append(o);names.append(name+' read');P.append(inv);names.append(name+' write')
    for dr in range(H):
        for dc in range(W):
            seen=set();o=[]
            for i in range(n):
                c=((dr*i)%H,(dc*i)%W)
                if c in seen: break
                seen.add(c);o.append(c[0]*W+c[1])
            if len(o)==n: add(o,f'2D{dr},{dc}')
    for k in range(1,n):
        if gcd(k,n)==1: add([(k*i)%n for i in range(n)],f'1D{k}')
    # columns, boustro etc + reversals
    for name,o in [('cols',[r*W+c for c in range(W) for r in range(H)]),('colsBU',[r*W+c for c in range(W) for r in range(H-1,-1,-1)]),('boustroR',[r*W+(c if r%2==0 else W-1-c) for r in range(H) for c in range(W)]),('boustroC',[r*W+c for c in range(W) for r in (range(H) if c%2==0 else range(H-1,-1,-1))])]:
        add(o,name); add(o[::-1],name+'rev')
    return np.array(P),names
out=[]
for axis in ('rows','cols'):
    L=11 if axis=='rows' else 26
    for a in range(L):
        for b in range(a+1,L+1):
            sub=G[a:b,:] if axis=='rows' else G[:,a:b]
            H,W=sub.shape
            if H*W<60: continue
            t=to_int(sub.ravel())
            P,names=perms_for(H,W)
            sc=scores(t[P])
            j=int(np.argmax(sc))
            # null: same for shuffled
            out.append((float(sc[j]),axis,a,b,names[j],''.join(sub.ravel()[P[j]])[:60]))
out.sort(reverse=True)
for o in out[:25]: print(round(o[0],3),o[1:])
