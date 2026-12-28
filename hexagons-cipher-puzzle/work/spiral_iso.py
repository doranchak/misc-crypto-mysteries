import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def ring(center,k,d0,cw):
    if k==0: return [center]
    r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k; out=[]
    for i in range(6):
        dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
        for _ in range(k): out.append((r,h)); r+=dd[0]; h+=dd[1]
    return out
def iso(x):
    m={}; return tuple(m.setdefault(v,len(m)) for v in x)
END=iso('ENDLESS')
center=(10,18)
seen=set()
for d0 in range(6):
  for cw in (0,1):
    for a,b in [(0,0),(1,0),(1,-1),(0,-1),(0,1),(-1,0),(-1,1)]:
        p=[]
        for k in range(0,10):
            rg=ring(center,k,d0,cw); s=int(round(a*k+b))%len(rg); p+=rg[s:]+rg[:s]
        seq=[col[c]for c in p]
        for rev in (0,1):
            ss=seq[::-1] if rev else seq
            runs=[(c,len(list(g))) for c,g in itertools.groupby(ss)]
            rl=[n for _,n in runs]
            key=tuple(rl)
            if key in seen: continue
            seen.add(key)
            pos=[i for i in range(len(rl)-6) if iso(rl[i:i+7])==END]
            # also colour-aware tokens
            tok=[f'{c}{n}' for c,n in runs]
            post=[i for i in range(len(tok)-6) if iso(tok[i:i+7])==END]
            print(d0,cw,a,b,rev,len(rl),'iso@',pos,'tokiso@',post)
print('----')
for (d0,cw,a,b) in [(2,1,-1,0),(0,1,1,0),(0,0,-1,0),(3,1,0,-1)]:
    p=[]
    for k in range(0,10):
        rg=ring(center,k,d0,cw); s=int(round(a*k+b))%len(rg); p+=rg[s:]+rg[:s]
    runs=[(c,len(list(g))) for c,g in itertools.groupby(col[c] for c in p)]
    print(d0,cw,a,b,len(runs),' '.join(f'{c}{n}' for c,n in runs))
