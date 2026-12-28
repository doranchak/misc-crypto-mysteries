# How often are consecutive 'symmetric 6-tuples' equal on rings 2..9, for each possible centre
import json
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def sides(center,k,d0=0):
    r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
    out=[]
    for i in range(6):
        dd=D[(d0+2+i)%6]; s=[]
        for _ in range(k): s.append((r,h)); r+=dd[0]; h+=dd[1]
        out.append(s)
    return out
res=[]
for center in col:
    rep=tot=0; ok=True
    for k in range(2,10):
        S=sides(center,k)
        if not all(c in col for s in S for c in s): ok=False;break
        vals=[tuple(col[S[s][j]] for s in range(6)) for j in range(k)]
        # include wrap from j=k-1 of side s to j=0 of side s+1 (rotated tuple)
        for j in range(k-1):
            tot+=1; rep+=vals[j]==vals[j+1]
    if ok: res.append((rep/tot,rep,tot,center))
res.sort(reverse=True)
for r in res[:8]: print(r)
print('n centres',len(res))
