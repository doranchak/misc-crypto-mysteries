"""Periodic Vigenere/Beaufort/Variant solver: per-column chi-square init + quadgram hill-climb over key letters."""
import sys, numpy as np, itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/ableskunk-beta-cipher-challenge/work'); import lm
EN=np.array([8.17,1.49,2.78,4.25,12.7,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.1,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07])/100
def dec(c,key,mode):
    k=np.array(key)[np.arange(len(c))%len(key)]
    return (c-k)%26 if mode=='vig' else (k-c)%26 if mode=='beau' else (c+k)%26
def qs(p):
    idx=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]; return lm.Q[idx].mean()
def solve(C,p,mode):
    c=np.array([ord(x)-65 for x in C]); key=[]
    for r in range(p):
        col=c[r::p]; best=None
        for s in range(26):
            d=dec(col,[s],mode); f=np.bincount(d,minlength=26)/len(d)
            chi=((f-EN)**2/EN).sum()
            if best is None or chi<best[0]: best=(chi,s)
        key.append(best[1])
    cur=qs(dec(c,key,mode)); improved=True
    while improved:
        improved=False
        for r in range(p):
            for s in range(26):
                k2=key[:]; k2[r]=s; v=qs(dec(c,k2,mode))
                if v>cur+1e-9: cur=v; key=k2; improved=True
    return cur,''.join(chr(x+65) for x in key),''.join(chr(x+65) for x in dec(c,key,mode))
if __name__=='__main__':
    C=sys.argv[1]; out=[]
    for p in range(1,int(sys.argv[2]) if len(sys.argv)>2 else 25):
        for mode in ('vig','beau','var'):
            s,k,pt=solve(C,p,mode); out.append((s,p,mode,k,pt))
    out.sort(reverse=True)
    for o in out[:8]: print(round(o[0],3),o[1],o[2],o[3])
