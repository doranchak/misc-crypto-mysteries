import sys; sys.path.insert(0,'.')
from common import *
FZ=np.load('F5zq.npy')
WL=[w.strip().upper() for w in open('/Users/doranchak/projects/github/azdecrypt-louiehelm/AZdecrypt/Misc/2-million-wordlist_english_jarlve_reddit.txt') if w.strip().isalpha()]
N=int(sys.argv[2]); W=int(sys.argv[3]); starts=[int(x) for x in sys.argv[1].split(',')]
vocab=[w for w in WL[:N+300] if len(w)>=2 or w in ('A','I')][:N]
bylen={}
for w in vocab: bylen.setdefault(len(w),[]).append(w)
arr={L:np.array([[ord(c)-65 for c in w] for w in ws],dtype=np.int64) for L,ws in bylen.items()}
templates=[('',''),('A',''),('THE',''),('MY',''),('','AND'),('','OF'),('','THE'),('','A')]
def run(s):
    WW=min(W,448-s); seg=A[s:s+WW]; best=[]
    for pre,mid in templates:
        P=np.array([ord(c)-65 for c in pre],dtype=np.int64); M=np.array([ord(c)-65 for c in mid],dtype=np.int64)
        for l1,a1 in arr.items():
            for l2,a2 in arr.items():
                L=len(P)+l1+len(M)+l2
                if L<5 or L>18: continue
                n1,n2=len(a1),len(a2)
                # key letter source per position j
                K=np.zeros((n1,n2,WW),dtype=np.int64)
                for j in range(WW):
                    r=j%L
                    if r<len(P): K[:,:,j]=P[r]
                    elif r<len(P)+l1: K[:,:,j]=a1[:,r-len(P)][:,None]
                    elif r<len(P)+l1+len(M): K[:,:,j]=M[r-len(P)-l1]
                    else: K[:,:,j]=a2[:,r-len(P)-l1-len(M)][None,:]
                Pl=(seg[None,None,:]-K)%26
                k=(((Pl[:,:,:-4]*26+Pl[:,:,1:-3])*26+Pl[:,:,2:-2])*26+Pl[:,:,3:-1])*26+Pl[:,:,4:]
                sc=FZ[k].mean(2)
                Zm=(Pl==25); Qm=(Pl==16)
                # tag: Z at j (not preceded by Z), Q at j+1, then (not Q) or (Q then not Q)
                Zp=np.concatenate([np.zeros((n1,n2,1),bool),Zm[:,:,:-1]],axis=2)
                Qn=np.concatenate([Qm[:,:,1:],np.zeros((n1,n2,1),bool)],axis=2)
                Qn2=np.concatenate([Qm[:,:,2:],np.zeros((n1,n2,2),bool)],axis=2)
                Qn3=np.concatenate([Qm[:,:,3:],np.zeros((n1,n2,3),bool)],axis=2)
                tag=(Zm&~Zp&Qn&(~Qn2 | (Qn2&~Qn3)))
                has=tag.any(2) & (Zm.sum(2)==1)
                sc=np.where(has,sc,-1)
                flat=sc.ravel()
                for t in np.argsort(-flat)[:3]:
                    i1,i2=divmod(int(t),n2)
                    best.append((float(flat[t]),pre+bylen[l1][i1]+mid+bylen[l2][i2]))
    best.sort(reverse=True)
    return best
for s in starts:
    b=run(s)
    print(s,[(round(a,1),k) for a,k in b[:12]],flush=True)
