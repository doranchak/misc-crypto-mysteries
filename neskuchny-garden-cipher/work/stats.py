import sys; sys.path.insert(0,sys.path[0] if False else __file__.rsplit('/',1)[0])
from data import *
from collections import Counter
print(len(CT)); c=Counter(CT); print(c.most_common()); print('missing',[x for x in A33 if x not in c])
n=len(CT); print('IC',sum(v*(v-1) for v in c.values())/n/(n-1))
for p in range(1,26):
    s=0
    for i in range(p):
        q=CT[i::p]; k=Counter(q); m=len(q)
        s+=sum(v*(v-1) for v in k.values())/(m*(m-1)) if m>1 else 0
    print(p,round(s/p,4),end=' | ')
print()
for L in (2,3):
    seen={}
    for i in range(n-L+1): seen.setdefault(CT[i:i+L],[]).append(i)
    print({k:v for k,v in seen.items() if len(v)>1})
