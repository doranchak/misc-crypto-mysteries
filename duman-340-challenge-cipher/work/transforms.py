import collections, random
c=[int(x) for x in open('cipher.num').read().split()]
N=len(c); M=57
def ic(x):
    cnt=collections.Counter(x); n=len(x)
    return sum(v*(v-1) for v in cnt.values())/(n*(n-1))*len(cnt), len(cnt)
def rep2(x):
    cnt=collections.Counter(zip(x,x[1:])); return sum(v-1 for v in cnt.values() if v>1)
def doublets(x): return sum(1 for a,b in zip(x,x[1:]) if a==b)
def report(name,x):
    i,u=ic(x); print(f'{name:28s} IC*u={i:.3f} uniq={u} bigramreps={rep2(x)} doublets={doublets(x)}')
report('raw',c)
for m in [57]:
    cs=[];s=0
    for v in c: s=(s+v)%m; cs.append(s)
    report(f'cumsum mod {m}',cs)
    alt=[];s=0
    for v in c: s=(v-s)%m; alt.append(s)
    report(f'alt cum (x=v-prev) mod {m}',alt)
    report('diff', [(c[i]-c[i-1])%m for i in range(1,N)])
    report('sum adj', [(c[i]+c[i-1])%m for i in range(1,N)])
    report('rev diff', [(c[i-1]-c[i])%m for i in range(1,N)])
