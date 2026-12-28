import json,itertools,sys
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]  # E NE NW W SW SE
center=tuple(map(int,sys.argv[1:3])) if len(sys.argv)>2 else (10,18)
def ring(center,k,d0=4,cw=False):
    # start at center + k*D[d0], walk
    r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
    out=[]
    for i in range(6):
        dd=D[(d0+2+i)%6]
        for _ in range(k):
            out.append((r,h)); r+=dd[0]; h+=dd[1]
    return out
for k in range(0,16):
    rg=ring(center,k) if k else [center]
    s=''.join(col.get(c,'?') for c in rg)
    print(k,len(rg),s)
