import sys;sys.path.insert(0,'.')
from common import *
import numpy as np, itertools
def pair_tables(c,p,alph):
    m=len(alph);F=np.zeros((p,m))
    for i,ch in enumerate(c): F[i%p,alph.index(ch)]+=1
    M={}
    for a in range(p):
        for b in range(p):
            if a<b: M[a,b]=np.array([np.dot(F[a],np.roll(F[b],-s)) for s in range(m)])
    return M
def best_shifts(c,p,alph,top=5):
    m=len(alph);M=pair_tables(c,p,alph)
    # exhaustive over relative shifts if small; else coordinate ascent
    res=[]
    import random
    rnd=random.Random(0)
    seen=set()
    for r in range(200):
        s=[0]+[rnd.randrange(m) for _ in range(p-1)]
        def tot(s): return sum(M[a,b][(s[b]-s[a])%m] for a in range(p) for b in range(a+1,p))
        cur=tot(s);imp=True
        while imp:
            imp=False
            for j in range(1,p):
                for v in range(m):
                    o=s[j];s[j]=v;t=tot(s)
                    if t>cur+1e-12:cur=t;imp=True
                    else:s[j]=o
        if tuple(s) not in seen: seen.add(tuple(s));res.append((cur,tuple(s)))
    res.sort(reverse=True)
    return res[:top]
if __name__=='__main__':
    i=int(sys.argv[1]);p=int(sys.argv[2]);c=ct(i)
    for alph in (KA,A):
        print([ (round(a,4),s) for a,s in best_shifts(c,p,alph)])
