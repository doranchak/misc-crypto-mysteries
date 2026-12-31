import numpy as np
from collections import Counter, defaultdict
s=open('ct.txt').read().strip()
t=[];ti=[];si=[];j=0
for k,c in enumerate(s):
    if c=='?': continue
    t.append(c); ti.append(j); si.append(k); j+=1
n=len(t)
def pooled(keyf):
    g=defaultdict(list)
    for i in range(n): g[keyf(i)].append(t[i])
    co=sum(sum(x*(x-1) for x in Counter(v).values()) for v in g.values()); pr=sum(len(v)*(len(v)-1) for v in g.values())
    return 26*co/pr if pr else 0
res=[]
for a in range(1,16):
    for b in range(1,40):
        for an,av in [('t',ti),('s',si)]:
            for bn,bv in [('t',ti),('s',si)]:
                if an==bn: continue
                v=pooled(lambda i:(av[i]%a,bv[i]%b))
                res.append((round(v,3),f'{an}%{a}',f'{bn}%{b}', a*b))
res.sort(reverse=True)
for r in res[:25]: print(r)
print('t%3,s%13', pooled(lambda i:(ti[i]%3,si[i]%13)))
print('t%39', pooled(lambda i:ti[i]%39), 's%39',pooled(lambda i:si[i]%39))
print('--- combos with 33..45 classes')
sub=[r for r in res if 33<=r[3]<=45]
for r in sub[:15]: print(r)
print('rank of t%3,s%13 among',len(sub))
import random
# null: random class assignment with 39 classes
vals=[]
for _ in range(500):
    lab=[random.randrange(39) for _ in range(n)]
    vals.append(pooled(lambda i:lab[i]))
print('random-39 null mean',np.mean(vals),'sd',np.std(vals),'P>=1.714',np.mean(np.array(vals)>=1.714))
print('--- s%13 combined with t%k')
for k in range(1,13): print(k, round(pooled(lambda i:(ti[i]%k,si[i]%13)),3), ' | t%12 & s%k:', round(pooled(lambda i:(ti[i]%12,si[i]%k)),3), ' | t%3 & s%k:', round(pooled(lambda i:(ti[i]%3,si[i]%k)),3), ' | t%3 & t%k:', round(pooled(lambda i:(ti[i]%3,ti[i]%k)),3))
