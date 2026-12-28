"""Simple substitution SA solver (quadgram LM from lm.py). usage: monosolve.py TEXT [restarts]"""
import sys, random, math, numpy as np
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/ableskunk-beta-cipher-challenge/work'); import lm
Q=lm.Q
def solve(C, restarts=20, iters=20000, seed=0):
    rng=random.Random(seed)
    c=np.array([ord(x)-65 for x in C])
    best=(-1e9,None)
    for r in range(restarts):
        key=list(range(26)); rng.shuffle(key); key=np.array(key)
        def sc(k):
            p=k[c]; idx=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]; return Q[idx].sum()
        cur=sc(key); T=len(C)*0.05
        bl=(cur,key.copy())
        for it in range(iters):
            a,b=rng.randrange(26),rng.randrange(26)
            if a==b: continue
            key[a],key[b]=key[b],key[a]
            s=sc(key)
            if s>cur or rng.random()<math.exp((s-cur)/T): cur=s
            else: key[a],key[b]=key[b],key[a]
            if cur>bl[0]: bl=(cur,key.copy())
            T=max(0.01,T*0.9997)
        if bl[0]>best[0]: best=bl
    k=best[1]
    return best[0]/(len(C)-3), ''.join(chr(k[x]+65) for x in c), k
if __name__=='__main__':
    C=sys.argv[1]
    s,p,k=solve(C,int(sys.argv[2]) if len(sys.argv)>2 else 20)
    print(round(s,3)); print(p)
