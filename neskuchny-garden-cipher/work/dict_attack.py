# Try every word of a Russian frequency list as the key, with А=1 and with А=0, for sum and difference.
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from data import *
import numpy as np
IX={c:i for i,c in enumerate(A33)}
words=[];seen=set()
big=np.full((33,33),0.5)
for l in open(sys.argv[1],encoding='utf8'):
    w,f=l.split(); w=w.upper(); f=int(f)
    if any(c not in IX for c in w): continue
    for a,b in zip(w,w[1:]): big[IX[a],IX[b]]+=f
    if 3<=len(w)<=24 and w not in seen: seen.add(w); words.append(w)
LP=np.log(big/big.sum(1,keepdims=True))
C=np.array([IX[c] for c in CT]); n=len(C)
clean=TEXT.replace('-\n','').replace('\n',' ')
w_id=[];k=0
for t in clean.split():
    m=sum(c in IX for c in t); w_id+= [k]*m; k+=1
w_id=np.array(w_id); same=w_id[1:]==w_id[:-1]
res=[]
for w in words:
    kk=np.array([IX[c] for c in w])[np.arange(n)%len(w)]
    for nm,p in (('C=P+K, А=1',(C-kk-1)%33),('C=P+K, А=0',(C-kk)%33),('C=K-P, А=1',(kk+1-C)%33),('C=K-P, А=0',(kk-C)%33)):
        res.append((LP[p[:-1],p[1:]][same].sum(),nm,w))
res.sort(reverse=True)
print(len(words),'key words x 4 conventions')
for s,nm,w in res[:8]: print(round(s,1),nm,w)
