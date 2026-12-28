import random, math
from collections import Counter
ct=open('results/ciphertext.txt').read().strip()
n=len(ct)
def split_chi(s, p=2):
    cols=[Counter(s[k::p]) for k in range(p)]
    tot=Counter(s); chi=0
    for ch,t in tot.items():
        for k in range(p):
            m=len(s[k::p]); e=t*m/len(s)
            chi+=(cols[k][ch]-e)**2/e
    return chi
def phi(s):
    c=Counter(s); m=len(s); return sum(v*(v-1) for v in c.values())/(m*(m-1))*26
random.seed(1)
for p in [2,3,4,5,31]:
    obs=split_chi(ct,p)
    sims=[]
    for _ in range(4000):
        l=list(ct); random.shuffle(l); sims.append(split_chi(''.join(l),p))
    print('period',p,'chi',round(obs,1),'p-value',sum(x>=obs for x in sims)/len(sims))
print('phi even',round(phi(ct[0::2]),3),'odd',round(phi(ct[1::2]),3))
# expected phi of halves for shuffled
sims=[]
for _ in range(2000):
    l=list(ct); random.shuffle(l); s=''.join(l); sims.append((phi(s[0::2])+phi(s[1::2]))/2)
print('avg half phi shuffled', round(sum(sims)/len(sims),3), 'observed', round((phi(ct[0::2])+phi(ct[1::2]))/2,3))
# Kasiski-like: coincidences at each offset
print('coincidences by shift (expected ~', round((n)*0.0479,1),'):')
res=[]
for d in range(1,90):
    co=sum(ct[i]==ct[i+d] for i in range(n-d)); exp=(n-d)*0.0479
    res.append((d,co,round(exp,1)))
for d,co,e in sorted(res,key=lambda x:-(x[1]-x[2]))[:15]: print(d,co,e)
# Doubled letters positions
print('doubles at', [(i,ct[i:i+2]) for i in range(n-1) if ct[i]==ct[i+1]])
# sequences of letter pairs where same-pair repeats by parity
for par in (0,1):
    pr=Counter(ct[i:i+2] for i in range(par,n-1,2))
    print('parity',par,'repeated bigrams',{k:v for k,v in pr.items() if v>1})
