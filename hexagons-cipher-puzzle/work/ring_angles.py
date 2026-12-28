import json, math
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
pos={(c['r'],c['h']):(c['cx'],c['cy']) for c in cells}
import sys
center=(10,18)
cx,cy=pos[center]
def hexdist(a,b):
    dr=abs(a[0]-b[0]); dh=abs(a[1]-b[1])
    return dr+max(0,(dh-dr)//2)
for k in range(1,12):
    ring=[c for c in col if hexdist(c,center)==k]
    ring.sort(key=lambda c: math.atan2(-(pos[c][1]-cy),pos[c][0]-cx)%(2*math.pi))
    s=''.join(col[c] for c in ring)
    # angles of colour changes
    ch=[]
    for i in range(len(ring)):
        a,b=ring[i-1],ring[i]
        if col[a]!=col[b]:
            ang=math.degrees(math.atan2(-(pos[b][1]-cy),pos[b][0]-cx))%360
            ch.append((round(ang),col[b]))
    print(k,len(ring),6*k,s)
    print('   changes->',ch)
