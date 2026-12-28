"""Viterbi for block Caesar: shift may change only at positions where i % b == o (free), else must stay."""
import sys, numpy as np, random
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/ableskunk-beta-cipher-challenge/work')
from wordshift_viterbi import COND
def bviterbi(C,b,o,mode='vig'):
    c=np.array([ord(x)-65 for x in C]); n=len(c); k=26
    A,B,Cc=np.meshgrid(np.arange(k),np.arange(k),np.arange(k),indexing='ij'); A=A.ravel();B=B.ravel();Cc=Cc.ravel()
    def pl(i,s): return (c[i]-s)%26 if mode=='vig' else (s-c[i])%26
    def allowed(i): return (i%b)==o
    V=np.where(((A==B)|allowed(1))&((B==Cc)|allowed(2)),0.0,-1e18)
    for i in range(3,n):
        ctx=(pl(i-3,A)*26+pl(i-2,B))*26+pl(i-1,Cc)
        newV=np.full(k**3,-1e18)
        for d in range(k):
            pd=pl(i,d)
            cand=V+COND[ctx,pd]
            if not allowed(i): cand=np.where(Cc==d,cand,-1e18)
            cand2=cand.reshape(k,k*k); mv=cand2.max(0)
            newV[np.arange(k*k)*k+d]=mv
        V=newV
    return float(V.max())
if __name__=='__main__':
    C=open('../src/ciphertext.txt').read().split('II.')[1].strip()
    l=list(C); random.seed(11); random.shuffle(l); S=''.join(l)
    for b in [int(x) for x in sys.argv[1:]]:
        r=max(bviterbi(C,b,o) for o in range(b)); s=max(bviterbi(S,b,o) for o in range(b))
        print(b,'real',round(r,1),'shuf',round(s,1),flush=True)
