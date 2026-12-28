# Concentric rings read separately (runs reset per ring), linear or cyclic; ENDLESS search
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def ring(center,k,d0,cw):
    if k==0: return [center]
    r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
    out=[]
    for i in range(6):
        dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
        for _ in range(k):
            out.append((r,h)); r+=dd[0]; h+=dd[1]
    return out
target=[5,14,4,12,5,19,19]
hits=[]
for center in col:
    for d0 in range(6):
        for cw in (0,1):
            allr=[]
            for k in range(0,16):
                rg=ring(center,k,d0,cw)
                if not all(c in col for c in rg): break
                s=[col[c] for c in rg]
                rl=[len(list(g)) for _,g in itertools.groupby(s)]
                allr.append(rl)
            # concatenated per-ring runs
            flat=[x for rl in allr for x in rl]
            for rev in (0,1):
                f=flat[::-1] if rev else flat
                for i in range(len(f)-6):
                    m=sum(a==b for a,b in zip(f[i:i+7],target))
                    if m>=4: hits.append((m,center,d0,cw,rev,i,f[i:i+7]))
            # cyclic ENDLESS on one ring: ring runs (cyclic) contain 5,14,4,12,5,19+19 merged? check ring of 78
print(len(hits)); hits.sort(key=lambda x:-x[0]); print(hits[:10])
