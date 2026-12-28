import numpy as np, itertools
import os; RR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','')
q=np.load(RR+'decote-it-please-initials/work/quad_en.npy').reshape(26,26,26,26).astype(np.float32)
L="OFOCOHRUC WTLHSLIAL AROHLWSDE HTEESDSAS ETRHUAERP DNMDAIEGN SBBALECEP EEODHUADL HSSSEAFLE".split()
R="NIDDHITEB NNEAYHUOW BHPUOATTS EEVRIEALH ELNTIGHHW OLELOHGNT".split()
P=np.array(list(itertools.permutations(range(9))),dtype=np.int8)
g=np.arange(9).reshape(3,3); D=[np.rot90(a,k).ravel() for a in (g,g.T) for k in range(4)]
def go(bl,nm):
    S=np.zeros(len(P),np.float32)
    for b in bl:
        x=np.array([ord(c)-65 for c in b]); best=None
        for d in D:
            T=x[d][P]; s=sum(q[T[:,i],T[:,i+1],T[:,i+2],T[:,i+3]] for i in range(6))
            best=s if best is None else np.maximum(best,s)
        S+=best
    S/=6*len(bl); o=np.argsort(-S)[:3]
    print(nm,'mean %.2f sd %.2f max z %.1f'%(S.mean(),S.std(),(S.max()-S.mean())/S.std()))
    for k in o:
        print('  %.3f'%S[k],P[k]+1,' '.join(max((''.join(b[d[i]] for i in P[k]) for d in D),key=lambda t:sum(q[tuple(ord(c)-65 for c in t[i:i+4])] for i in range(6))) for b in bl))
go(L,'LEFT'); go(R,'RIGHT'); go(L+R,'BOTH')
