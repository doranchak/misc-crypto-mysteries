"""Columnar transposition hill-climb, widths 2..24, both directions (rows->cols and cols->rows).
Output: best score per width + key; plaintext candidates to results/columnar_candidates.txt"""
import sys, random, numpy as np
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/kubricks-encoded-message/work')
import ng
def perm_rows_to_cols(n,key):
    # encipher: write plaintext row-wise width w, read columns in order of key (key[i]=rank of column i)
    w=len(key); order=sorted(range(w),key=lambda c:key[c])
    p=[]  # p[j] = plaintext index of ciphertext position j
    for c in order:
        p.extend(range(c,n,w))
    inv=np.empty(n,dtype=np.int64); inv[np.array(p)]=np.arange(n)
    return inv   # plaintext[i] = ct[inv[i]]
def perm_cols_to_rows(n,key):
    inv=perm_rows_to_cols(n,key)
    # the other direction: ct = plaintext permuted by inv instead
    p=np.empty(n,dtype=np.int64); p[inv]=np.arange(n)
    return p
def solve(ct,w,mode,restarts=30,iters=3000,rng=random):
    x=ng.enc(ct); n=len(ct); f=perm_rows_to_cols if mode==0 else perm_cols_to_rows
    best=(-1e9,None)
    for r in range(restarts):
        key=list(range(w)); rng.shuffle(key)
        cur=ng.score_idx(x[f(n,key)])
        for it in range(iters):
            k2=key[:]
            if rng.random()<0.5:
                i,j=rng.sample(range(w),2); k2[i],k2[j]=k2[j],k2[i]
            else:  # rotate block / move
                i,j=sorted(rng.sample(range(w),2)); seg=k2[i:j+1]; k2[i:j+1]=seg[1:]+seg[:1]
            s=ng.score_idx(x[f(n,k2)])
            if s>=cur: cur,key=s,k2
        if cur>best[0]: best=(cur,key)
    pt=''.join(ct[i] for i in f(n,best[1]))
    return best[0],best[1],pt
if __name__=='__main__':
    ct=ng.CT if len(sys.argv)<2 else sys.argv[1]
    out=open('/Users/doranchak/projects/github/misc-crypto-mysteries/kubricks-encoded-message/results/columnar_candidates.txt','a')
    random.seed(1)
    for mode in (0,1):
        for w in range(2,25):
            s,k,pt=solve(ct,w,mode,restarts=12 if w>6 else 4,iters=2500)
            print(mode,w,round(s/(len(ct)-3),3),k,flush=True)
            out.write(f'{mode}\t{w}\t{s/(len(ct)-3):.3f}\t{k}\t{pt}\n')
