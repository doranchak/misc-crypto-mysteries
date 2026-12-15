import sys
sys.path.insert(0,'.')
from detect import cyc_score
M=57
c=[int(x) for x in open(sys.argv[1]).read().split()]
N=len(c)
res=[]
def add(name,x): res.append((cyc_score(x,M),name))
cs=[];s=0
for v in c: s=(s+v)%M; cs.append(s)
add('cumsum',cs)
cs=[];s=0
for v in c: s=(s-v)%M; cs.append(s)
add('cumsum neg',cs)
alt=[];s=0
for v in c: s=(v-s)%M; alt.append(s)
add('x=v-prev',alt)
for a in range(1,M):
    add(f'prog a={a}', [(v-a*i)%M for i,v in enumerate(c)])
    # quadratic progressive
for a in range(1,M):
    add(f'mult a={a}', [(v*a)%M for v in c])  # multiplicative relabel (57 not prime: 3*19)
# reversed text cumsum
r=c[::-1]
cs=[];s=0
for v in r: s=(s+v)%M; cs.append(s)
add('rev cumsum',cs)
res.sort(reverse=True)
for r in res[:12]: print(r)
