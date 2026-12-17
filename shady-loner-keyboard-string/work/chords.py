"""Digit co-occurrence inside digit runs vs. a weighted-sampling null (finger-chord test).
Null: each run of length L = L digits drawn without replacement with weights = observed digit counts."""
import os, collections, itertools, random, json
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
runs = [''.join(g) for k,g in itertools.groupby(s, key=lambda c: c.isdigit())]
D=runs[1::2]
dc=collections.Counter(''.join(D))
def wsample(k):
    pool=dict(dc); res=[]
    for _ in range(k):
        tot=sum(pool.values()); x=random.random()*tot
        for d,w in list(pool.items()):
            x-=w
            if x<=0: break
        res.append(d); del pool[d]
    return res
co=collections.Counter()
for r in D:
    for a,b in itertools.combinations(sorted(r),2): co[a+b]+=1
random.seed(5); T=3000
exp=collections.Counter()
for _ in range(T):
    for r in D:
        for a,b in itertools.combinations(sorted(wsample(len(r))),2): exp[a+b]+=1
rows=[]
for a,b in itertools.combinations('0123456789',2):
    o=co[a+b]; e=exp[a+b]/T
    rows.append((round(o/e,2),a+b,o,round(e,1)))
rows.sort()
print('lowest obs/exp:', rows[:8]); print('highest obs/exp:', rows[-8:])
json.dump(rows, open(os.path.join(root,'results','digit_pair_cooccurrence.json'),'w'))
