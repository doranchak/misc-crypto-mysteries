import json
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def spiral(center,d0,cw,K=16,shift=0):
    path=[center]
    for k in range(1,K+1):
        r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
        ring=[]
        for i in range(6):
            dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
            for _ in range(k):
                ring.append((r,h)); r+=dd[0]; h+=dd[1]
        path+=ring
    return path
def runs(seq):
    out=[];prev=None
    for x in seq:
        if x==prev: out[-1]+=1
        else: out.append(1); prev=x
    return out
best=[]
for center in col:
    for d0 in range(6):
        for cw in (0,1):
            p=[c for c in spiral(center,d0,cw) if c in col]
            rl=runs([col[c] for c in p])
            best.append((len(rl),center,d0,cw,len(p)))
best.sort()
print(best[:10])
print()
for center in [(10,18),(11,19),(10,20),(9,19)]:
  for d0 in range(6):
    for cw in (0,1):
        p=[c for c in spiral(center,d0,cw,K=9)]
        rl=runs([col.get(c,'?') for c in p])
        print(center,d0,cw,col[center],rl[:40])
