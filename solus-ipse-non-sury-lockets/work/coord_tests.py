import itertools, numpy as np, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from analyze_strings import D
S=[d[1] for d in D]; lat=np.array([d[2] for d in D]); lon=np.array([d[3] for d in D])
def corr(a,b): 
    a=np.array(a,float); b=np.array(b,float)
    return abs(np.corrcoef(a,b)[0,1]) if a.std()>0 else 0
best=[]
for perm in itertools.permutations(range(10,14)):
    val={**{str(i):i for i in range(10)},**dict(zip('sury',perm))}
    V=[[val[c] for c in s] for s in S]
    full=[sum(v*14**(7-i) for i,v in enumerate(x)) for x in V]
    # halves
    for split in range(2,7):
        h1=[sum(v*14**(split-1-i) for i,v in enumerate(x[:split])) for x in V]
        h2=[sum(v*14**(7-split-i) for i,v in enumerate(x[split:])) for x in V]
        for nm,(a,b) in {'h1lat,h2lon':(h1,h2),'h1lon,h2lat':(h2,h1)}.items():
            best.append((min(corr(a,lat),corr(b,lon)),perm,split,nm))
    # bit de-interleave (geohash style) of 31-bit value
    for nb in (30,31,32):
        ev=[];od=[]
        for n in full:
            bits=[(n>>(nb-1-i))&1 for i in range(nb)]
            e=int(''.join(map(str,bits[0::2])),2); o=int(''.join(map(str,bits[1::2])),2)
            ev.append(e); od.append(o)
        best.append((min(corr(ev,lon),corr(od,lat)),perm,nb,'interleave lon-even'))
        best.append((min(corr(ev,lat),corr(od,lon)),perm,nb,'interleave lat-even'))
    # linear model n = a*lat + b*lon + c
    A=np.c_[lat,lon,np.ones(10)]; y=np.array(full,float)
    res=np.linalg.lstsq(A,y,rcond=None); pred=A@res[0]; r2=1-((y-pred)**2).sum()/((y-y.mean())**2).sum()
    best.append((r2,perm,0,'linear full~lat+lon R2'))
best.sort(reverse=True)
for b in best[:8]: print(round(b[0],3),b[1:])
# baseline: random strings, same tests distribution of max
rng=np.random.default_rng(1); mx=[]
for t in range(200):
    rs=[''.join(rng.choice(list('0123456789sury'),8)) for _ in range(10)]
    bb=0
    for perm in [(10,11,12,13)]:
        val={**{str(i):i for i in range(10)},**dict(zip('sury',perm))}
        V=[[val[c] for c in s] for s in rs]
        for split in range(2,7):
            h1=[sum(v*14**(split-1-i) for i,v in enumerate(x[:split])) for x in V]
            h2=[sum(v*14**(7-split-i) for i,v in enumerate(x[split:])) for x in V]
            bb=max(bb,min(corr(h1,lat),corr(h2,lon)),min(corr(h2,lat),corr(h1,lon)))
    mx.append(bb)
print('random baseline (1 perm, halves): 95th pct of best min-corr =',round(np.percentile(mx,95),3),' (x24 perms -> expect higher)')
