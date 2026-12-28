"""Change-point segmentation: maximize sum of Dirichlet-multinomial log marginal likelihoods of segments
(alpha=0.5 per letter) minus penalty per segment. Segments with peaked letter distributions = one alphabet."""
import sys, numpy as np, random
from math import lgamma
C=open(sys.argv[1]).read().split('II.')[1].strip() if len(sys.argv)>1 else open('../src/ciphertext.txt').read().split('II.')[1].strip()
def segll(counts,n,a=0.5):
    return lgamma(26*a)-lgamma(26*a+n)+sum(lgamma(a+x)-lgamma(a) for x in counts)
def seg(C,pen,minlen=10):
    n=len(C); c=[ord(x)-65 for x in C]
    pref=np.zeros((n+1,26),dtype=int)
    for i,x in enumerate(c): pref[i+1]=pref[i]; pref[i+1][x]+=1
    best=[-1e18]*(n+1); bp=[0]*(n+1); best[0]=0
    for j in range(minlen,n+1):
        for i in range(0,j-minlen+1):
            if best[i]<-1e17: continue
            v=best[i]+segll(pref[j]-pref[i],j-i)-pen
            if v>best[j]: best[j]=v; bp[j]=i
    cuts=[];j=n
    while j>0: cuts.append(j); j=bp[j]
    return best[n], sorted(cuts)
if __name__=='__main__':
    for pen in (0,5,10,20):
        s,cuts=seg(C,pen); print('real',pen,round(s,1),cuts)
        l=list(C); random.seed(3); random.shuffle(l)
        s2,cuts2=seg(''.join(l),pen); print('shuf',pen,round(s2,1),cuts2)
