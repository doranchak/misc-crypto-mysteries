# Rotational structure about the centre cell: colour agreement and boundary agreement under 60-degree rotations
import json
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
center=(10,18)
def to_cube(p):
    r,h=p[0]-center[0],p[1]-center[1]
    # doubled coords -> axial: q=(h-r)/2, rr=r
    q=(h-r)//2; return (q,r,-q-r)
def from_cube(c):
    q,r,s=c; return (r+center[0], 2*q+r+center[1])
def rot60(c):
    x,y,z=c; return (-z,-x,-y)
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
for n in range(1,6):
    same=tot=0; bsame=btot=0
    for p in col:
        if max(abs(v) for v in to_cube(p))>9: continue
        c=to_cube(p)
        for _ in range(n): c=rot60(c)
        q=from_cube(c)
        if q in col:
            tot+=1; same+=col[p]==col[q]
            for d in D[:3]:
                p2=(p[0]+d[0],p[1]+d[1])
                if p2 not in col: continue
                c2=to_cube(p2)
                for _ in range(n): c2=rot60(c2)
                q2=from_cube(c2)
                if q2 in col:
                    btot+=1; bsame+= (col[p]!=col[p2])==(col[q]!=col[q2])
    print(n*60,'colour agree',round(same/tot,3),tot,'boundary agree',round(bsame/btot,3),btot)
