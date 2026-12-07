import numpy as np, math, os
A=' abcdefghijklmnopqrstuvwxyz'; V=27
# path: any large lowercase English text (a subtitle sample was used; not included)
def build(path='subs_sample.txt', out='lm4.npy', lam=(0.4,0.3,0.2,0.1)):
    if os.path.exists(out): return np.load(out)
    txt=' '.join(open(path).read().split())
    s=np.frombuffer(txt.encode(),dtype=np.uint8).astype(np.int64)
    s=np.where(s==32,0,s-96)
    def counts(k):
        ids=np.zeros(len(s)-k+1,dtype=np.int64)
        for j in range(k): ids=ids*V+s[j:len(s)-k+1+j]
        return np.bincount(ids,minlength=V**k).astype(np.float64).reshape((V,)*k)
    c1,c2,c3,c4=(counts(k) for k in (1,2,3,4))
    p1=(c1+1)/(c1.sum()+V)
    def cond(c):
        d=c.sum(axis=-1,keepdims=True); return np.where(d>0,c/np.maximum(d,1),1.0/V)
    l4,l3,l2,l1=lam
    P=l4*cond(c4)+l3*cond(c3)[None]+l2*cond(c2)[None,None]+l1*p1[None,None,None]
    lp=np.log(P)
    np.save(out,lp); return lp
if __name__=='__main__':
    lp=build(); print(lp.shape)
