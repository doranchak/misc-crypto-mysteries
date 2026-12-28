# 2-row (and 3-row) zigzag bands as reading paths
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
rows=sorted(set(r for r,h in col))
target=[5,14,4,12,5,19,19]
res=[]
for start in (-1,0):
    for bous in (0,1):
        for order in (0,1):
            path=[]
            bands=[(r,r+1) for r in range(start,22,2)]
            for bi,(r1,r2) in enumerate(bands):
                hs=sorted(set([h for (rr,h) in col if rr in (r1,r2)]))
                band=[(r1 if (h+r1)%2==0 else r2,h) for h in hs]
                band=[c for c in band if c in col]
                if order: band=band[::-1]
                if bous and bi%2: band=band[::-1]
                path+=band
            rl=[len(list(g)) for _,g in itertools.groupby(col[c] for c in path)]
            hit=max(sum(a==b for a,b in zip(rl[i:i+7],target)) for i in range(len(rl)-6))
            res.append((len(rl),hit,start,bous,order,len(path)))
print(res)
