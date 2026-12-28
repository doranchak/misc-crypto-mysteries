# Archimedean-spiral orderings of the cells around a centre; minimise number of colour runs
import json, math, itertools
import numpy as np
cells=json.load(open('results/cells.json'))
P=np.array([[c['cx'],c['cy']] for c in cells]); C=np.array([1 if c['c']=='G' else 0 for c in cells])
target=[5,14,4,12,5,19,19]
res=[]
for (cx,cy) in [(501.5,499.5),(500,500),(498.5,500)]:
    dx=P[:,0]-cx; dy=-(P[:,1]-cy)
    r=np.hypot(dx,dy); th=np.arctan2(dy,dx)
    for cw in (1,-1):
        for th0 in np.radians(np.arange(0,360,5)):
            a=((cw*(th-th0))%(2*np.pi))/(2*np.pi)
            for p in np.arange(30,70,1.0):
                n=np.round(r/p-a)
                t=n+a
                order=np.argsort(t,kind='stable')
                seq=C[order]
                rl=[len(list(g)) for _,g in itertools.groupby(seq.tolist())]
                hit=max((sum(x==y for x,y in zip(rl[i:i+7],target)) for i in range(len(rl)-6)),default=0)
                res.append((len(rl),hit,cx,cw,round(math.degrees(th0)),p))
res.sort()
print(res[:10])
print(sorted(res,key=lambda x:-x[1])[:10])
