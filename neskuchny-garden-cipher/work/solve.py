# Word-list driven Vigenere/Beaufort hill-climber (33-letter alphabet), word breaks as written.
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from data import *
import math,random,time
import numpy as np
FREQ=sys.argv[1]
IX={c:i for i,c in enumerate(A33)}
N=34 # 33 = space
cnt=np.zeros((N,)*4)
W={}
for l in open(FREQ,encoding='utf8'):
    p=l.split()
    if len(p)!=2: continue
    w=p[0].upper(); f=int(p[1])
    if f<5 or any(c not in IX for c in w): continue
    W[w]=W.get(w,0)+f
    s=[33,33,33]+[IX[c] for c in w]+[33]
    g=f**0.75
    for i in range(3,len(s)): cnt[s[i-3],s[i-2],s[i-1],s[i]]+=g
# interpolated smoothing
def norm(a): return a/np.maximum(a.sum(-1,keepdims=True),1)
p4=norm(cnt);p3=norm(cnt.sum(0));p2=norm(cnt.sum((0,1)));p1=cnt.sum((0,1,2));p1/=p1.sum()
LP=np.log(.6*p4+.25*p3[None]+.1*p2[None,None]+.04*p1+.01/N)
words=TEXT.replace('-\n','').replace('\n',' ').translate({ord(c):None for c in ',;:!'}).split()
seq=[33,33,33];pos=[]
for w in words:
    for c in w: pos.append(len(seq)); seq.append(IX[c])
    seq.append(33)
seq=np.array(seq);pos=np.array(pos);n=len(pos);C=seq[pos].copy()
def dec(key,mode,P):
    k=key[np.arange(n)%P]
    return (C-k)%33 if mode=='vig' else ((k-C)%33 if mode=='beau' else (C+k)%33)
def score(key,mode,P):
    s=seq.copy(); s[pos]=dec(key,mode,P)
    return LP[s[:-3],s[1:-2],s[2:-1],s[3:]].sum()
def show(key,mode,P):
    s=dec(key,mode,P); o=[];j=0
    for w in words: o.append(''.join(A33[x] for x in s[j:j+len(w)])); j+=len(w)
    return ' '.join(o)
random.seed(1)
res=[]
for mode in ('vig','beau'):
  for P in range(1,21):
    best=(-1e9,None)
    for r in range(30):
        key=np.array([random.randrange(33) for _ in range(P)]); sc=score(key,mode,P); imp=True
        while imp:
            imp=False
            for i in random.sample(range(P),P):
                old=key[i]; b=(sc,old)
                for v in range(33):
                    key[i]=v; q=score(key,mode,P)
                    if q>b[0]+1e-9: b=(q,v)
                key[i]=b[1]
                if b[0]>sc+1e-9: sc=b[0]; imp=True
        if sc>best[0]: best=(sc,key.copy())
    res.append((best[0],mode,P,best[1])); print(mode,P,round(best[0],1),''.join(A33[x] for x in best[1]),flush=True)
res.sort(key=lambda r:-r[0])
with open(__file__.rsplit('/',2)[0]+'/results/vig_scan.txt','w') as f:
    for s,m,P,k in res: f.write(f"{s:.1f} {m} {P} {''.join(A33[x] for x in k)} {show(k,m,P)}\n")
