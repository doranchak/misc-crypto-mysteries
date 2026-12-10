import json,collections,math,random
d=json.load(open('work/cipher.json'))
b=d['body']; N=len(b)
def ioc(s):
    c=collections.Counter(s); n=len(s)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>1 else 0
print('N',N,'IoC',round(ioc(b),5),'x26',round(26*ioc(b),3))
full=d['full']; print('full IoC',round(ioc(full),5))
# periodic IoC
res=[]
for p in range(1,61):
    cols=[b[i::p] for i in range(p)]
    res.append((p,sum(ioc(c) for c in cols)/p))
for p,v in res: print(p,round(v*26,3),end=' | ')
print()
# repeats count n-grams
def reps(s,n):
    c=collections.Counter(s[i:i+n] for i in range(len(s)-n+1))
    return sum(1 for v in c.values() if v>1)
print('repeats n=3..8',[reps(b,n) for n in range(3,9)])
# shuffled baseline
random.seed(1)
bl=list(b); arr=[]
for t in range(200):
    random.shuffle(bl); arr.append([reps(''.join(bl),n) for n in (3,4,5)])
print('shuffled mean', [sum(a[i] for a in arr)/len(arr) for i in range(3)])
# doubles
c2=collections.Counter(b[i:i+2] for i in range(N-1))
dbl=sum(v for k,v in c2.items() if k[0]==k[1])
c=collections.Counter(b)
exp=sum(v*v for v in c.values())/N
print('doubles',dbl,'expected random',round(exp,1))
print({k:v for k,v in c2.items() if k[0]==k[1]})
# distance between repeated symbol: distribution of gaps 1..30
gap=collections.Counter()
last={}
for i,ch in enumerate(b):
    if ch in last: gap[i-last[ch]]+=1
    last[ch]=i
print('gap hist', [gap[g] for g in range(1,31)])
