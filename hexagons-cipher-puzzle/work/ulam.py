# Square (Ulam) spirals on the offset array, from every start cell, all 8 orientations
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ col[(r,h)] for h in sorted(h for rr,h in col if rr==r)] for r in rows]
R=len(grid);C=len(grid[0])
target=[5,14,4,12,5,19,19]
def ulam(i0,j0,dirs):
    i,j=i0,j0; out=[(i,j)]; step=1; k=0
    while len(out)<4*R*C:
        for _ in range(2):
            di,dj=dirs[k%4]; k+=1
            for _ in range(step):
                i+=di;j+=dj; out.append((i,j))
        step+=1
        if step>2*max(R,C)+2: break
    return out
base=[(0,1),(-1,0),(0,-1),(1,0)]
orients=[]
for s in range(4):
    d=base[s:]+base[:s]; orients.append(d); orients.append([(a,-b) for a,b in d])
best=[];hits=[]
for i0 in range(R):
    for j0 in range(C):
        for o in orients:
            p=[(i,j) for i,j in ulam(i0,j0,o) if 0<=i<R and 0<=j<C]
            seq=[grid[i][j] for i,j in p]
            rl=[len(list(g)) for _,g in itertools.groupby(seq)]
            best.append((len(rl),i0,j0))
            for st in range(len(rl)-6):
                m=sum(a==b for a,b in zip(rl[st:st+7],target))
                if m>=5: hits.append((m,i0,j0,o,st,rl[st:st+7]))
best.sort(); print(best[:5]); print(len(hits)); print(hits[:10])
