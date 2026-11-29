import itertools, json
from canon import load
gl=load('fit_out4.json')
cr=[(0,'T','H'),(1,'E','R'),(2,'E','_'),(3,'A','R')]
perms4=list(itertools.permutations(range(4)))
def achievable(stars):
    # stars: 4 crib stars (a1,a2,s); return set of normalized 4-tuples of values mod 32
    out={}
    for order in itertools.permutations(range(3)):
        widths=[2,2,1]
        for p1 in perms4:
            for p2 in perms4:
                for pol in (0,1):
                    vals=[]
                    for a1,a2,s in stars:
                        d=[p1[a1],p2[a2],s^pol]
                        v=0
                        for f in order: v=(v<<widths[f])|d[f]
                        vals.append(v)
                    norm=tuple((x-vals[0])%32 for x in vals)
                    out.setdefault(norm,[]).append((order,p1,p2,pol))
    return out
tops=[(gl[g][1]['UL'],gl[g][1]['UR'],gl[g][1]['cu']) for g,_,_ in cr]
bots=[(gl[g][1]['LL'],gl[g][1]['LR'],gl[g][1]['cl']) for g,_,_ in cr]
AT=achievable(tops); AB=achievable(bots)
print(len(AT),len(AB),'achievable normalized tuples')
res=[]
for roles in ('TB','BT'):
  for s in range(32):
    def v(ch): return s if ch=='_' else ord(ch)-65
    c1=[v(a) for _,a,_ in cr]; c2=[v(b) for _,_,b in cr]
    for al,be in itertools.product(range(-4,5),repeat=2):
        t=[(al*x+be*y)%32 for x,y in zip(c1,c2)]
        nt=tuple((x-t[0])%32 for x in t)
        if nt in AT:
            res.append(('top',roles,s,al,be))
        if nt in AB:
            res.append(('bot',roles,s,al,be))
# pair compatible top&bottom
tops_ok=[(r[2],r[3],r[4]) for r in res if r[0]=='top' and r[1]=='TB']
bots_ok=[(r[2],r[3],r[4]) for r in res if r[0]=='bot' and r[1]=='TB']
from collections import defaultdict
bs=defaultdict(list)
for s,al,be in bots_ok: bs[s].append((al,be))
found=0
for s,al,be in tops_ok:
    for ga,de in bs.get(s,[]):
        # nondegenerate: matrix invertible-ish
        if (al*de-be*ga)%2==1:
            found+=1
            if found<=40: print('s',s,'top',(al,be),'bot',(ga,de))
print('combos',found)
