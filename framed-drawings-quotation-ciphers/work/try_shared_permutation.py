import numpy as np, itertools, time
import os; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','')
q=np.load(R+'decote-it-please-initials/work/quad_en.npy'); print(q.shape,q.dtype,q.min(),q.max())
q=q.reshape(26,26,26,26).astype(np.float32)
L="OFOCOHRUC WTLHSLIAL AROHLWSDE HTEESDSAS ETRHUAERP DNMDAIEGN SBBALECEP EEODHUADL HSSSEAFLE".split()
Rr="NIDDHITEB NNEAYHUOW BHPUOATTS EEVRIEALH ELNTIGHHW OLELOHGNT".split()
P=np.array(list(itertools.permutations(range(9))),dtype=np.int8)
def A(bl): return np.array([[ord(c)-65 for c in b] for b in bl])
def within(bl,name):
    M=A(bl); s=np.zeros(len(P),np.float32)
    for b in M:
        T=b[P]
        for i in range(6): s+=q[T[:,i],T[:,i+1],T[:,i+2],T[:,i+3]]
    s/=len(bl)*6
    o=np.argsort(-s)[:4]
    print(name,'mean %.2f sd %.2f'%(s.mean(),s.std()))
    for k in o: print('  %.3f'%s[k],P[k]+1,' '.join(''.join(chr(65+x) for x in b[P[k]]) for b in M))
t=time.time()
within(L,'LEFT within'); within(Rr,'RIGHT within'); within(L+Rr,'BOTH within')
# across: read cell k of every block, blocks permuted
def across(bl,name):
    M=A(bl).T; n=len(bl)
    PP=np.array(list(itertools.permutations(range(n))),dtype=np.int8); s=np.zeros(len(PP),np.float32)
    for b in M:
        T=b[PP]
        for i in range(n-3): s+=q[T[:,i],T[:,i+1],T[:,i+2],T[:,i+3]]
    s/=9*(n-3); o=np.argsort(-s)[:4]
    print(name,'mean %.2f sd %.2f'%(s.mean(),s.std()))
    for k in o: print('  %.3f'%s[k],PP[k]+1,' '.join(''.join(chr(65+x) for x in b[PP[k]]) for b in M))
across(L,'LEFT across'); across(Rr,'RIGHT across')
print(time.time()-t,'s')
