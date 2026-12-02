"""Long-lag coincidence spikes: do they share a period, and do block-shuffle nulls reproduce them?"""
import json, numpy as np, math, collections
C=json.load(open('corrected.json')); s=C['digits']; a=np.array([int(c) for c in s]); N=len(a)
cnt=np.bincount(a,minlength=10); p0=((cnt/N)**2).sum()
def lagz(a, maxlag=3000):
    z=np.empty(maxlag)
    for lag in range(1,maxlag+1):
        z[lag-1]=((a[:-lag]==a[lag:]).mean()-p0)/math.sqrt(p0*(1-p0)/(N-lag))
    return z
obs=lagz(a); hi=[i+1 for i in range(19,3000) if obs[i]>4]
print('lags with z>4:', hi)
print('pairwise gcds:', collections.Counter(math.gcd(x,y) for i,x in enumerate(hi) for y in hi[i+1:]).most_common(6))
rng=np.random.default_rng(2)
for B in (3268,1000,300,100,50):
    out=[]
    for t in range(4):
        b=a.copy()
        for i in range(0,N,B): seg=b[i:i+B]; rng.shuffle(seg); b[i:i+B]=seg
        out.append(int((lagz(b)[19:]>4).sum()))
    print(f'shuffle within {B}-digit blocks: z>4 counts at lags>=20 {out}')
