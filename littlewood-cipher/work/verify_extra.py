import json, math, random, sys
sys.argv=['x']
import numpy as np
from qg import score as qscore
d=json.load(open('../results/report_data.json'))
ds=[k['delta'] for k in d['key'] if k['delta'] is not None]
print('delta range', min(ds), max(ds), 'first', ds[:3], 'last', ds[-3:])
# restarts agreement
def letters(s): return ''.join(c for c in s.upper() if c.isalpha())
CT=letters(open('ct.txt').read())
def E(r):
    l=math.log10(r); return int(math.floor((l-math.floor(l))*1e7+0.5))
N=24681
def dec(t,start): return ''.join(chr((ord(c)-65-(E(N+start+i)%100)%26)%26+65) for i,c in enumerate(t))
G=[CT[5*i:5*i+5] for i in range(12)]
D=[[dec(G[g],5*k) for k in range(12)] for g in range(12)]
tail=dec(CT[60:100],60)
def tot(p): return qscore(''.join(D[p[k]][k] for k in range(12))+tail)
random.seed(1); finals=[]
for r in range(40):
    p=list(range(12)); random.shuffle(p); cur=tot(p); T=5.0
    for it in range(20000):
        i,j=random.sample(range(12),2); p[i],p[j]=p[j],p[i]; nw=tot(p)
        if nw>cur or random.random()<math.exp((nw-cur)/T): cur=nw
        else: p[i],p[j]=p[j],p[i]
        T=max(0.05,T*0.9997)
    finals.append(tuple(x+1 for x in p))
from collections import Counter
print(Counter(finals).most_common(3))
