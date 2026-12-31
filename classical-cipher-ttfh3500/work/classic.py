import numpy as np, random
from collections import Counter, defaultdict
s=open('ct.txt').read().strip()
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
t=[A.index(c) for c in s if c!='?']; n=len(t)
def pooled(classf, vals):
    g=defaultdict(list)
    for i in range(n):
        k=classf(i)
        if k is None: continue
        g[k].append(vals[i])
    co=0; pr=0
    for v in g.values():
        c=Counter(v); co+=sum(x*(x-1) for x in c.values()); m=len(v); pr+=m*(m-1)
    return 26*co/pr if pr else 0, pr
tests={
 'i%3':lambda i:i%3,
 'C[i-1]':lambda i:t[i-1] if i>=1 else None,
 'i%3,C[i-1]':lambda i:(i%3,t[i-1]) if i>=1 else None,
 'C[i-2]':lambda i:t[i-2] if i>=2 else None,
 'C[i-3]':lambda i:t[i-3] if i>=3 else None,
 'i%3,C[i-3]':lambda i:(i%3,t[i-3]) if i>=3 else None,
 'C[i+1]':lambda i:t[i+1] if i+1<n else None,
 'i%3,C[i+1]':lambda i:(i%3,t[i+1]) if i+1<n else None,
 'i%2,C[i-1]':lambda i:(i%2,t[i-1]) if i>=1 else None,
 'i%6':lambda i:i%6,
 'i%12':lambda i:i%12,
}
# value: C[i] itself; and differences
for name,f in tests.items():
    r1=pooled(f,t)
    r2=pooled(f,[(t[i]-t[i-1])%26 if i else 0 for i in range(n)])
    print(f'{name:12s} C:{r1[0]:.2f} (pairs {r1[1]})  C-Cprev:{r2[0]:.2f}')
# null: shuffled text
random.seed(1); tt=t[:]; 
vals=[]
for _ in range(200):
    random.shuffle(tt); t2=tt
    g=defaultdict(list)
    for i in range(1,n): g[(i%3,t2[i-1])].append(t2[i])
    co=sum(sum(x*(x-1) for x in Counter(v).values()) for v in g.values()); pr=sum(len(v)*(len(v)-1) for v in g.values())
    vals.append(26*co/pr)
print('null i%3,C[i-1] mean',np.mean(vals),'sd',np.std(vals))
