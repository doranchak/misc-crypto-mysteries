import sys;sys.path.insert(0,'.')
from common import *
import numpy as np
def colcorr(c,p,alph):
    m=len(alph)
    F=np.zeros((p,m))
    for i,ch in enumerate(c):
        if ch in alph: F[i%p,alph.index(ch)]+=1
    F=F/F.sum(1,keepdims=True)
    tot=0;cnt=0
    for a in range(p):
        for b in range(a+1,p):
            M=np.array([np.dot(F[a],np.roll(F[b],s)) for s in range(m)])
            tot+=M.max()*m;cnt+=1
    return tot/cnt
if __name__=='__main__':
    i=int(sys.argv[1]);p=int(sys.argv[2]);drop=sys.argv[3] if len(sys.argv)>3 else ''
    c=ct(i)
    words=set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha() and 4<=len(w.strip())<=12)
    words|={'KRYPTOS','PALIMPSEST','ABSCISSA','PROVENANCE','PELLEGRIN','ARCHIVE','NEEDLE','KNOT','THREAD','SANBORN'}
    base=A.replace(drop,'') if drop else A
    seen={}
    for w in words:
        alph=keyed(''.join(ch for ch in w if ch!=drop),base)
        if alph in seen: continue
        seen[alph]=w
    res=[]
    for alph,w in seen.items():
        res.append((colcorr(c,p,alph),w,alph))
    res.sort(reverse=True)
    for r in res[:15]: print(round(r[0],3),r[1],r[2])
