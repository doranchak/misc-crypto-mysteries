# Over all ring-reading frames (6 start corners x 2 directions x start shifts 0,+-1,+-k), rings 0..9 around the centre:
# run counts, and which frames show the ENDLESS pattern at the start / decode consistently to a 44-letter text
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
C=(10,18)
def ring(k,d0,cw):
    if k==0: return [C]
    r,h=C[0]+D[d0][0]*k, C[1]+D[d0][1]*k; out=[]
    for i in range(6):
        dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
        for _ in range(k): out.append((r,h)); r+=dd[0]; h+=dd[1]
    return out
def iso(x):
    m={}; return tuple(m.setdefault(v,len(m)) for v in x)
END=iso('ENDLESS')
counts=[];isohits=[];frames=set()
for d0 in range(6):
  for cw in (0,1):
    for name,sf in [('0',lambda k:0),('+1',lambda k:1),('-1',lambda k:-1),('+k',lambda k:k),('-k',lambda k:-k)]:
        p=[]
        for k in range(10):
            rg=ring(k,d0,cw); s=sf(k)%len(rg); p+=rg[s:]+rg[:s]
        key=tuple(p)
        if key in frames: continue
        frames.add(key)
        rl=[len(list(g)) for _,g in itertools.groupby(col[c] for c in p)]
        counts.append(len(rl))
        if iso(rl[:7])==END: isohits.append((d0,cw,name,len(rl),p[1]))
print('distinct frames',len(frames),'run counts min/max',min(counts),max(counts))
print('ENDLESS pattern at start:',isohits)
