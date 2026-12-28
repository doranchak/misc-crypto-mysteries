# Spirals (rings 0..16) skipping off-grid cells, forward & reversed; look for ENDLESS runs anywhere
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def ring(center,k,d0,cw,shift):
    if k==0: return [center]
    r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
    out=[]
    for i in range(6):
        dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
        for _ in range(k):
            out.append((r,h)); r+=dd[0]; h+=dd[1]
    s=shift(k)%len(out)
    return out[s:]+out[:s]
target=[5,14,4,12,5,19,19]
shifts={'0':lambda k:0,'k-1':lambda k:k-1,'-1':lambda k:-1,'1':lambda k:1,'-k+1':lambda k:-(k-1)}
hits=[]
for center in col:
    if vis[center]<0.99: continue
    for d0 in range(6):
        for cw in (0,1):
            for sn,sf in shifts.items():
                p=[c for k in range(0,17) for c in ring(center,k,d0,cw,sf) if c in col]
                for rev in (0,1):
                    pp=p[::-1] if rev else p
                    rl=[len(list(g)) for _,g in itertools.groupby(col[c] for c in pp)]
                    for i in range(len(rl)-6):
                        m=sum(a==b for a,b in zip(rl[i:i+7],target))
                        if m>=5: hits.append((m,center,d0,cw,sn,rev,i,rl[i:i+7],len(rl)))
hits.sort(key=lambda x:-x[0])
print(len(hits))
for h in hits[:20]: print(h)
