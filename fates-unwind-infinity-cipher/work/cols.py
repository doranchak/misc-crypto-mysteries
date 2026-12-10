import json,collections
d=json.load(open('work/cipher.json')); b=d['body']
P=8
cols=[b[i::P] for i in range(P)]
syms=sorted(set(b),key=lambda x:-b.count(x))
def ioc(s):
    c=collections.Counter(s); n=len(s); return 26*sum(v*(v-1) for v in c.values())/(n*(n-1))
print('per-col IoC',[round(ioc(c),3) for c in cols],[len(c) for c in cols])
def cross(a,bb):
    ca=collections.Counter(a); cb=collections.Counter(bb)
    return 26*sum(ca[x]*cb[x] for x in ca)/(len(a)*len(bb))
print('cross-IoC matrix')
for i in range(P):
    print(i,' '.join(f'{cross(cols[i],cols[j]):.2f}' for j in range(P)))
print('symbol counts per column (rows=symbol)')
print('sym '+' '.join(f'{i:>4}' for i in range(P)))
for s in syms:
    print(f'{s:>3} '+' '.join(f'{cols[i].count(s):>4}' for i in range(P)), b.count(s))
