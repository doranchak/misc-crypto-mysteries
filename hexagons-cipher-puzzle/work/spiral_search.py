# Search hex spiral / ring readings whose colour-run lengths start with ENDLESS (5,14,4,12,5,19,19)
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
# 6 directions in (dr,dh): E, NE, NW, W, SW, SE (r grows downward)
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def spiral(center,d0,cw,K=14,shift=0):
    path=[center]
    for k in range(1,K+1):
        r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
        ring=[]
        for i in range(6):
            dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
            for _ in range(k):
                ring.append((r,h)); r+=dd[0]; h+=dd[1]
        ring=ring[shift%len(ring):]+ring[:shift%len(ring)]
        path+=ring
    return path
def runs(seq):
    out=[];prev=None
    for x in seq:
        if x==prev: out[-1][1]+=1
        else: out.append([x,1]); prev=x
    return out
target=[5,14,4,12,5,19,19]
hits=[]
for center in col:
    if vis[center]<0.99: continue
    for d0 in range(6):
        for cw in (0,1):
            for shift in (0,1,-1):
                p=spiral(center,d0,cw,shift=shift)
                seq=[col.get(c,'?') for c in p]
                if '?' in seq: seq=seq[:seq.index('?')]
                rl=[n for _,n in runs(seq)]
                for off in (0,-1,1):
                    t=[x+off for x in target]
                    for i in range(len(rl)-6):
                        m=sum(1 for a,b in zip(rl[i:i+7],t) if a==b)
                        if m>=4: hits.append((m,center,d0,cw,shift,off,i,rl[i:i+7]))
hits.sort(reverse=True)
for h in hits[:20]: print(h)
