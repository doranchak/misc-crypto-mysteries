# 7-hex flower (rosette) tilings: count complete flowers, colour stats of centres/petals
import json
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]  # E NE NW W SW SE
def add(a,b,k=1): return (a[0]+k*b[0],a[1]+k*b[1])
# flower lattice vectors: 2*E + NE  and its rotation
for chir in (0,1):
    if chir==0: v1=add(add((0,0),D[0],2),D[1]); v2=add(add((0,0),D[1],2),D[2])
    else: v1=add(add((0,0),D[0],2),D[5]); v2=add(add((0,0),D[5],2),D[4])
    for off in [(0,0)]+[d for d in D]:
        centers=set()
        for a in range(-20,21):
            for b in range(-20,21):
                c=(off[0]+a*v1[0]+b*v2[0], off[1]+a*v1[1]+b*v2[1])
                if c in col: centers.add(c)
        complete=[c for c in centers if all(add(c,d) in col for d in D)]
        completefull=[c for c in complete if vis[c]>=0.99 and all(vis[add(c,d)]>=0.99 for d in D)]
        g=sum(col[c]=='G' for c in complete)
        print(chir,off,'v',v1,v2,'centers',len(centers),'complete',len(complete),'all-full',len(completefull),'G centres',g)
print('--- per-position G fraction among complete flowers')
for chir in (0,1):
    if chir==0: v1=add(add((0,0),D[0],2),D[1]); v2=add(add((0,0),D[1],2),D[2])
    else: v1=add(add((0,0),D[0],2),D[5]); v2=add(add((0,0),D[5],2),D[4])
    for off in [(0,0)]+[d for d in D]:
        centers=set()
        for a in range(-20,21):
            for b in range(-20,21):
                c=(off[0]+a*v1[0]+b*v2[0], off[1]+a*v1[1]+b*v2[1])
                if c in col: centers.add(c)
        complete=[c for c in centers if all(add(c,d) in col for d in D)]
        n=len(complete)
        fr=[sum(col[c]=='G' for c in complete)]+[sum(col[add(c,d)]=='G' for c in complete) for d in D]
        print(chir,off,n,fr)
