import json,collections,sys,math
d=json.load(open('cipher.json')); b=d['body']
dels=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else []
s=''.join(c for i,c in enumerate(b) if i not in dels); N=len(s)
def ioc(x):
    c=collections.Counter(x); n=len(x); return 26*sum(v*(v-1) for v in c.values())/(n*(n-1))
print('period IoC:',' '.join(f'{p}:{sum(ioc(s[i::p]) for i in range(p))/p:.3f}' for p in range(1,41)))
cols=[s[i::8] for i in range(8)]
print('col IoC',[round(ioc(c),2) for c in cols])
def cross(a,bb):
    ca=collections.Counter(a); cb=collections.Counter(bb); return 26*sum(ca[x]*cb[x] for x in ca)/(len(a)*len(bb))
for i in range(8): print(i,' '.join(f'{cross(cols[i],cols[j]):.2f}' for j in range(8)))
syms=sorted(set(s),key=lambda x:-s.count(x))
print('sym '+' '.join(f'{i:>4}' for i in range(8)))
for x in syms: print(f'{x:>3} '+' '.join(f'{cols[i].count(x):>4}' for i in range(8)), s.count(x))
