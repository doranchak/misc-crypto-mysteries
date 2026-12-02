import os
import numpy as np, sys
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
Q={l:np.load(f'{W}/quad_{l}.npy').astype(np.float32) for l in ('fr','en')}
ct=sys.argv[1]; pl=sys.argv[2]; kl=sys.argv[3]; BEAM=int(sys.argv[4]) if len(sys.argv)>4 else 20000
lam=float(sys.argv[5]) if len(sys.argv)>5 else 1.0
C=np.array([ord(c)-65 for c in ct]); n=len(C)
def run(L):
    # P quads (end m) become determined at step s = max((m-3..m) mod L) -- all key pos <= s
    pq={s:[] for s in range(L)}
    for m in range(3,n):
        ks=[(m-d)%L for d in range(4)]
        pq[max(ks)].append(m)
    kq={s:([s] if s>=3 else []) for s in range(L)}
    beam=np.zeros((1,0),dtype=np.int64); sc=np.zeros(1,dtype=np.float32)
    for s in range(L):
        B=beam.shape[0]
        nb=np.concatenate([np.repeat(beam,26,0),np.tile(np.arange(26),B)[:,None]],1)
        ns=np.repeat(sc,26)
        for m in pq[s]:
            idx=0
            for d in (3,2,1,0):
                j=m-d; idx=idx*26+(C[j]-nb[:,j%L])%26
            ns=ns+Q[pl][idx]
        for m in kq[s]:
            idx=((nb[:,m-3]*26+nb[:,m-2])*26+nb[:,m-1])*26+nb[:,m]
            ns=ns+lam*Q[kl][idx]
        if len(ns)>BEAM:
            top=np.argpartition(-ns,BEAM)[:BEAM]; nb=nb[top]; ns=ns[top]
        beam,sc=nb,ns
    o=np.argsort(-sc)[:5]
    out=[]
    for i in o:
        K=beam[i]; P=(C-np.resize(K,n))%26
        norm=sc[i]/((n-3)+lam*max(L-3,1))
        out.append((norm,''.join(chr(65+x) for x in K),''.join(chr(65+x) for x in P)))
    return out
Ls=range(int(sys.argv[6]),int(sys.argv[7])+1) if len(sys.argv)>7 else range(4,34)
for L in Ls:
    for norm,K,P in run(L)[:2]:
        print(pl,kl,L,'%.3f'%norm,K,P,flush=True)
