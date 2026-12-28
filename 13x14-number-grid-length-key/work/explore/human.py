import random, collections, re
G=[l.split() for l in open('grid.txt')]
rows=[''.join(r) for r in G]
use=[r for k,r in enumerate(rows) if k not in (2,3,9)]
def stats(rs):
    adj=[(r[i],r[i+1]) for r in rs for i in range(len(r)-1)]
    n=len(adj)
    dbl=sum(a==b for a,b in adj)
    step1=sum(abs(int(a)-int(b))==1 for a,b in adj)
    diffs=collections.Counter((int(b)-int(a))%10 for a,b in adj)
    return n,dbl,step1,diffs
n,dbl,step1,diffs=stats(use)
print('adj pairs',n,'doubles',dbl,'exp',n/10,'±1 steps',step1,'exp',n*0.18)
print('diff mod10 counts',sorted(diffs.items()))
# simulate random
sims=[]
for _ in range(20000):
    rs=[''.join(random.choice('0123456789') for _ in range(13)) for _ in use]
    sims.append(stats(rs)[1])
sims.sort(); print('random doubles p(<=%d)='%dbl, sum(s<=dbl for s in sims)/len(sims))
# A1Z26 english baseline
txt=open('/usr/share/dict/words').read().split()[:0]
sample="it was the best of times it was the worst of times it was the age of wisdom it was the age of foolishness it was the epoch of belief it was the epoch of incredulity it was the season of light it was the season of darkness it was the spring of hope it was the winter of despair we had everything before us we had nothing before us"
s=re.sub('[^a-z]','',sample)
a1=''.join(str(ord(c)-96) for c in s)
a2=''.join('%02d'%(ord(c)-96) for c in s)
for name,x in (('A1Z26',a1),('A1Z26-02d',a2)):
    d=sum(x[i]==x[i+1] for i in range(len(x)-1))/(len(x)-1)
    c=collections.Counter(x); print(name,'double rate',round(d,3),'digit freq',''.join(f'{k}:{v*100//len(x)} ' for k,v in sorted(c.items())))
