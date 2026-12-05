import sys; sys.path.insert(0,'.')
from common import *
def probe(i,nz,nq,lo=0,hi=448):
    L0=nz+nq
    frag=np.concatenate([(A[i:i+nz]+1)%26,(A[i+nz:i+L0]+10)%26])
    out=[]
    for L in range(max(L0,6),31):
        chunks=[]
        for j in (-2,-1,1,2):
            a=i+j*L
            if a<lo or a+L0>hi: continue
            p=(A[a:a+L0]-frag)%26
            chunks.append(p)
        if not chunks: continue
        sc=np.mean([fs(c) for c in chunks])
        out.append((round(sc,1),L,[''.join(chr(x+65) for x in c) for c in chunks]))
    out.sort(reverse=True)
    return out
if __name__=='__main__':
    i,nz,nq=map(int,sys.argv[1:4]); lo=int(sys.argv[4]) if len(sys.argv)>4 else 0; hi=int(sys.argv[5]) if len(sys.argv)>5 else 448
    for o in probe(i,nz,nq,lo,hi)[:5]: print(o)
