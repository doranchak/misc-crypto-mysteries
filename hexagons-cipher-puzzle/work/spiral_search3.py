# Spirals about the image-centre cell with generalized ring-start shifts; A1Z26 ENDLESS + isomorph at start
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
target=[5,14,4,12,5,19,19]
def iso(x):
    m={}; return tuple(m.setdefault(v,len(m)) for v in x)
END=iso('ENDLESS')
best=[]
for center in [(10,18),(9,17),(9,19),(11,17),(11,19),(10,16),(10,20)]:
  for d0 in range(6):
    for cw in (0,1):
      for a in (0,0.5,1,-0.5,-1,1.5,-1.5,2,-2):
        for b in (-2,-1,0,1,2):
          for kmin in (0,1,2):
            p=[]
            for k in range(kmin,10):
                rg=ring(center,k,d0,cw)
                s=int(round(a*k+b))%len(rg)
                p+=rg[s:]+rg[:s]
            seq=[col.get(c,"X") for c in p]
            for rev in (0,1):
                ss=seq[::-1] if rev else seq
                rl=[len(list(g)) for _,g in itertools.groupby(ss)]
                m=max(sum(x==y for x,y in zip(rl[i:i+7],target)) for i in range(len(rl)-6))
                isostart=iso(rl[:7])==END
                best.append((m,isostart,len(rl),center,d0,cw,a,b,kmin,rev))
best.sort(key=lambda x:(-x[0],x[2]))
print(best[:8])
print('iso at start:',[x for x in best if x[1]][:10])
print('min runs',sorted(best,key=lambda x:x[2])[:5])
