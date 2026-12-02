import json, collections, random, math, sys
import numpy as np
sys.path.insert(0,'.')
from fingerprint import repeats, fingerprint
s=json.load(open('corrected.json'))['digits']; N=len(s)
rng=random.Random(7)
def markov(k, seed):
    r=random.Random(seed); c=collections.defaultdict(collections.Counter)
    for i in range(k,len(s)): c[s[i-k:i]][s[i]]+=1
    out=s[:k]
    while len(out)<N:
        d=c[out[-k:]]; ks=list(d); out+=r.choices(ks,weights=[d[x] for x in ks])[0]
    return out
res={}
for L in (6,7,8,9,10):
    res[L]={'obs':repeats(s,L)}
for k in (1,2,3):
    sims=[markov(k,100+i) for i in range(20)]
    for L in (6,7,8,9,10):
        v=[repeats(x,L) for x in sims]; res[L][f'markov{k}']=(float(np.mean(v)),float(np.std(v)))
for L,v in res.items(): print(L, v)
json.dump(res,open('repeat_vs_markov.json','w'))
# lag coincidence (kappa) for periodicity
a=np.array([int(c) for c in s]); kap=[]
cnt=np.bincount(a,minlength=10); p0=((cnt/N)**2).sum()
for lag in range(1,3001):
    m=(a[:-lag]==a[lag:]).mean(); kap.append(m)
kap=np.array(kap); sd=np.sqrt(p0*(1-p0)/(N-np.arange(1,3001)))
z=(kap-p0)/sd
top=np.argsort(-z)[:12]
print('p0',p0,'top lag z:',[(int(t+1),round(float(z[t]),1)) for t in top])
print('lags 1..12 z:',[round(float(x),1) for x in z[:12]])
print('count |z|>4 for lags>=20:', int((np.abs(z[19:])>4).sum()), 'of', len(z)-19)
json.dump({'lag':list(range(1,3001)),'z':[round(float(x),2) for x in z]},open('lag_kappa.json','w'))
# per-page drift
pages=json.load(open('corrected.json'))['pages_raw']
rows=[]
for i,p in enumerate(pages):
    d=p.replace("'",'')
    f=fingerprint(d); c=collections.Counter(d)
    rows.append({'page':i+1,'IoC':round(f['IoC'],4),'doubles':round(f['doubles O/E'],2),'mirror':round(f['mirror-finger O/E'],2),
                 'roll':round(f['inward/outward roll'],2),'pm1':round(f['numeric ±1 O/E'],2),
                 'freq':{k:round(c[k]/len(d)*100,1) for k in '0123456789'}})
    print(rows[-1])
json.dump(rows,open('per_page.json','w'))
