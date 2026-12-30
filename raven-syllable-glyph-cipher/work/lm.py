import numpy as np, re, os
ALPHA='abcdefghijklmnopqrstuvwxyz'
class SLM:
    def __init__(self, text, lam=(0.4,0.3,0.2,0.1)):
        V=27; self.V=V
        s=np.frombuffer(text.encode(),dtype=np.uint8).astype(np.int64)
        s=np.where(s==32,0,s-96)
        def counts(k):
            ids=np.zeros(len(s)-k+1,dtype=np.int64)
            for j in range(k): ids=ids*V+s[j:len(s)-k+1+j]
            return np.bincount(ids,minlength=V**k).astype(np.float64).reshape((V,)*k)
        c1,c2,c3,c4=(counts(k) for k in (1,2,3,4))
        p1=(c1+1)/(c1.sum()+V)
        def cond(c):
            d=c.sum(axis=-1,keepdims=True); return np.where(d>0,c/np.maximum(d,1),1.0/V)
        p2,p3,p4=cond(c2),cond(c3),cond(c4)
        l4,l3,l2,l1=lam
        P=l4*p4+l3*p3[None]+l2*p2[None,None]+l1*p1[None,None,None]
        self.lp=np.log(P).ravel()
    def score(self,ids):
        V=self.V; a=np.concatenate([[0,0,0],ids,[0]])
        k=((a[:-3]*V+a[1:-2])*V+a[2:-1])*V+a[3:]
        return float(self.lp[k].sum())
def get_lm(cache='/private/tmp/claude-501/s/662165816230/scratchpad/work/lm.npy'):
    lm=SLM.__new__(SLM); lm.V=27
    if os.path.exists(cache): lm.lp=np.load(cache); return lm
    t=open('/Users/doranchak/projects/github/zkc-server/data/corpus-big.txt',errors='ignore').read(20_000_000).lower()
    t=re.sub('[^a-z]+',' ',t)
    m=SLM(t); np.save(cache,m.lp); return m
