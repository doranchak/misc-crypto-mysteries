import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def ring(center,k):
    r,h=center[0]+D[4][0]*k, center[1]+D[4][1]*k; out=[]
    for i in range(6):
        dd=D[(4+2+i)%6]
        for _ in range(k): out.append((r,h)); r+=dd[0]; h+=dd[1]
    return out
def cyc_runs(s):
    n=sum(1 for i in range(len(s)) if s[i]!=s[i-1])
    return max(n,1) if n else 1
for center in sorted(col):
    tot=[];ok=True
    for k in range(1,11):
        rg=ring(center,k)
        if not all(c in col for c in rg): break
        tot.append(cyc_runs([col[c] for c in rg]))
    if len(tot)>=8:
        print(center,col[center],tot, 'sum2-9',sum(tot[1:9]) if len(tot)>=9 else None)
