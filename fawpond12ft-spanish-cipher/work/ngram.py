import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lm, numpy as np
def build(order=5):
    fn=f'lm{order}.npy'
    if os.path.exists(fn): return np.load(fn)
    q=open('dl/quijote.txt',encoding='utf-8').read(); a=q.find('*** START'); b=q.find('*** END')
    e=open('/Users/doranchak/projects/github/misc-crypto-mysteries/vcu-sidewalk-note/work/es_corpus.txt',encoding='utf-8').read()
    T=np.frombuffer(lm.norm(q[a:b]+e).encode(),dtype=np.uint8).astype(np.int64)-65
    # counts for orders 1..order
    probs=None
    for k in range(1,order+1):
        idx=np.zeros(len(T)-k+1,dtype=np.int64)
        for j in range(k): idx=idx*26+T[j:len(T)-k+1+j]
        cnt=np.bincount(idx,minlength=26**k).astype(np.float64).reshape(-1,26)  # ctx(k-1) x letter
        ctxc=cnt.sum(1,keepdims=True)
        types=(cnt>0).sum(1,keepdims=True)
        if probs is None:
            probs=(cnt+1)/(ctxc+26)  # 1 x 26
        else:
            # Witten-Bell: lam=c/(c+types)
            lam=ctxc/(ctxc+types+1e-9)
            lower=np.tile(probs,(26,1)) if probs.shape[0]==26**(k-2) else None
            # lower-order probs indexed by ctx suffix (last k-2 letters) -> ctx index mod 26**(k-2)
            suf=np.arange(26**(k-1))%(26**(k-2))
            lower=probs[suf]
            probs=np.where(ctxc>0,lam*(cnt/np.maximum(ctxc,1))+(1-lam)*lower,lower)
    L=np.log(probs).astype(np.float32)  # 26**(order-1) x 26
    np.save(fn,L); return L
if __name__=='__main__':
    L=build(5); print(L.shape)
