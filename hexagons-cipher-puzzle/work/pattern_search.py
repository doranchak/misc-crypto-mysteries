# Isomorph search: ENDLESS pattern (x0 x1 x2 x3 x0 x4 x4) over run-length streams, k runs per letter
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ (r,h) for h in sorted(h for rr,h in col if rr==r)] for r in rows]
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def spiral(center,d0,cw,K=13):
    path=[center]
    for k in range(1,K+1):
        r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
        for i in range(6):
            dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
            for _ in range(k):
                path.append((r,h)); r+=dd[0]; h+=dd[1]
    return path
def runs(seq):
    return [(k,len(list(g))) for k,g in itertools.groupby(seq)]
paths={}
for cn,g in {'all':grid,'core':[row[1:] for row in grid[1:-1]],'notop':grid[1:],'nobot':grid[:-1]}.items():
    RR=len(g);CC=len(g[0])
    paths[cn+'row']=[[g[i][j] for j in range(CC)] for i in range(RR)]
    paths[cn+'col']=[[g[i][j] for i in range(RR)] for j in range(CC)]
for ax in ('d1','d2'):
    gr={}
    for (r,h) in col:
        k=h+r if ax=='d1' else h-r
        gr.setdefault(k,[]).append((r,(r,h)))
    paths[ax]=[[c for _,c in sorted(v)] for k,v in sorted(gr.items())]
# derive streams
streams={}
for name,L in paths.items():
    for bous in (0,1):
        LL=[l[::-1] if bous and i%2 else l for i,l in enumerate(L)]
        for rev in (0,1):
            L2=[l[::-1] for l in LL[::-1]] if rev else LL
            s=[col[c] for l in L2 for c in l]
            streams[(name,bous,rev,'stream')]=[n for _,n in runs(s)]
            pl=[]
            for l in L2: pl+= [n for _,n in runs([col[c] for c in l])]
            streams[(name,bous,rev,'perline')]=pl
            streams[(name,bous,rev,'Gonly')]=[n for k,n in runs(s) if k=='G']
            streams[(name,bous,rev,'Bonly')]=[n for k,n in runs(s) if k=='B']
for center in col:
    if vis[center]<0.99: continue
    for d0 in range(6):
        for cw in (0,1):
            p=[c for c in spiral(center,d0,cw) if c in col]
            s=[col[c] for c in p]
            streams[('spiral',center,d0,cw,'f')]=[n for _,n in runs(s)]
            streams[('spiral',center,d0,cw,'r')]=[n for _,n in runs(s[::-1])]
pat=[0,1,2,3,0,4,4]
hits=[]
for key,rl in streams.items():
    for k in (1,2,3,4):
        for i in range(len(rl)-7*k+1):
            T=[tuple(rl[i+j*k:i+(j+1)*k]) for j in range(7)]
            m={}
            ok=True
            for p,t in zip(pat,T):
                if p in m:
                    if m[p]!=t: ok=False;break
                else:
                    if t in m.values(): ok=False;break
                    m[p]=t
            if ok: hits.append((k,key,i,T))
from collections import Counter
print(Counter(h[0] for h in hits))
for h in hits:
    if h[0]>=2: print(h)
print([h for h in hits if h[0]==1 and h[2]<=2][:30])
