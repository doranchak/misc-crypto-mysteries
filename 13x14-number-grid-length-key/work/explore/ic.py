import collections, random
G=[l.split() for l in open('grid.txt')]
rows=[''.join(r) for r in G]
def ic(s):
    c=collections.Counter(s); N=len(s); return sum(v*(v-1) for v in c.values())/(N*(N-1))*len(set(s)) if N>1 else 0
S=''.join(r for k,r in enumerate(rows) if k!=2)  # exclude row3
print('len',len(S),'IC*10 digits',ic(S))
for ph in (0,1):
    pairs=[S[i:i+2] for i in range(ph,len(S)-1,2)]
    c=collections.Counter(pairs)
    print('phase',ph,'distinct',len(c),'of',len(pairs),'IC*100',sum(v*(v-1) for v in c.values())/(len(pairs)*(len(pairs)-1))*100, c.most_common(8))
# within-row pairs
pairs=[r[i:i+2] for k,r in enumerate(rows) if k!=2 for i in range(0,12,2)]
c=collections.Counter(pairs); print('inrow pairs distinct',len(c),len(pairs),c.most_common(10))
# random baseline
sims=[]
for _ in range(2000):
    x=''.join(random.choice('0123456789') for _ in range(len(S)))
    p=[x[i:i+2] for i in range(0,len(x)-1,2)]
    cc=collections.Counter(p); sims.append(sum(v*(v-1) for v in cc.values())/(len(p)*(len(p)-1))*100)
sims.sort(); print('random pair IC 5/50/95%',sims[100],sims[1000],sims[1900])
# repeated substrings length>=4
from collections import defaultdict
for L in (6,5,4):
    d=defaultdict(list)
    for i in range(len(S)-L+1): d[S[i:i+L]].append(i)
    reps={k:v for k,v in d.items() if len(v)>1}
    print(L,reps)
# adjacent-equal digits count vs expect
print('doubles',sum(S[i]==S[i+1] for i in range(len(S)-1)),'expected',(len(S)-1)/10)
# differences between successive digits
