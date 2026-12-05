import sys, itertools; sys.path.insert(0,'.')
from common import *
def run(i,nz,nq,extra=5,margin=25):
    L0=nz+nq; out=[]
    for L in range(max(L0,4),L0+extra+1):
        fixed={}; ok=True
        for x in range(i,i+L0):
            v=(A[x]+(1 if x<i+nz else 10))%26
            if x%L in fixed and fixed[x%L]!=v: ok=False; break
            fixed[x%L]=v
        if not ok: continue
        free=[j for j in range(L) if j not in fixed]
        s=max(0,i-margin); e=min(448,i+L0+margin)
        idxs=np.array([x for x in range(s,e) if not (i<=x<i+L0)])
        # score left and right pieces separately
        left=np.arange(s,i); right=np.arange(i+L0,e)
        G=np.array(list(itertools.product(range(26),repeat=len(free))),dtype=np.int64) if free else np.zeros((1,0),dtype=np.int64)
        key=np.zeros((len(G),L),dtype=np.int64)
        for j,v in fixed.items(): key[:,j]=v
        for t,j in enumerate(free): key[:,j]=G[:,t]
        sc=np.zeros(len(G),dtype=np.float32)
        CH=100000
        for c in range(0,len(G),CH):
            tot=0; n=0
            for part in (left,right):
                if len(part)<5: continue
                P=(A[part][None,:]-key[c:c+CH][:,part%L])%26
                k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
                tot=tot+F5[k].sum(1); n+=k.shape[1]
            sc[c:c+CH]=tot/n
        t=int(np.argmax(sc))
        out.append((float(sc[t]),L,''.join(chr(x+65) for x in key[t])))
    return out
if __name__=='__main__':
    for spec in sys.argv[1:]:
        i,nz,nq=map(int,spec.split(','))
        r=run(i,nz,nq)
        r.sort(reverse=True)
        print(spec,[(round(a,1),L,k) for a,L,k in r[:3]],flush=True)
