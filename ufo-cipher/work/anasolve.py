#!/opt/homebrew/bin/python3.11
"""Substitution + per-word anagram solver.
Score = sum over cipher words of log10 P(best dictionary word whose letter multiset equals the decrypted multiset);
unknown multiset -> PEN per word. SA over an injective symbol->letter key."""
import sys, random, math
from collections import defaultdict
VOC=sys.argv[2] if len(sys.argv)>2 else 'vocab100k.txt'
NV=int(sys.argv[3]) if len(sys.argv)>3 else 30000
PEN=float(sys.argv[4]) if len(sys.argv)>4 else -9.0
seed=int(sys.argv[5]) if len(sys.argv)>5 else 1
ms={}
for i,line in enumerate(open(VOC)):
    if i>=NV: break
    w,p=line.split(); w=w.upper()
    if not w.isalpha(): continue
    if len(w)==1 and w not in ('A','I'): continue
    k=''.join(sorted(w)); p=float(p)
    if k not in ms or ms[k][0]<p: ms[k]=(p,w)
words=open(sys.argv[1]).read().split()
syms=sorted(set(''.join(words)))
idx={c:i for i,c in enumerate(syms)}
W=[[idx[c] for c in w] for w in words]
L='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def wscore(key,w):
    k=''.join(sorted(L[key[c]] for c in w))
    r=ms.get(k); return r[0] if r else PEN
def total(key): return sum(wscore(key,w) for w in W)
# which words contain each symbol
occ=defaultdict(set)
for j,w in enumerate(W):
    for c in w: occ[c].add(j)
random.seed(seed)
best=(-1e9,None)
for rst in range(int(sys.argv[6]) if len(sys.argv)>6 else 20):
    perm=list(range(26)); random.shuffle(perm); key=perm[:]   # key[sym]=letter; slots >=len(syms) unused
    ws=[wscore(key,w) for w in W]; cur=sum(ws)
    T0,T1,N=float(sys.argv[7]) if len(sys.argv)>7 else 3.0,0.05,int(sys.argv[8]) if len(sys.argv)>8 else 60000
    lb,lk=cur,key[:]
    for it in range(N):
        T=T0*(T1/T0)**(it/N)
        a=random.randrange(len(syms)); b=random.randrange(26)
        if a==b: continue
        key[a],key[b]=key[b],key[a]
        aff=occ[a]|(occ[b] if b<len(syms) else set())
        new={j:wscore(key,W[j]) for j in aff}
        d=sum(new[j]-ws[j] for j in aff)
        if d>=0 or random.random()<math.exp(d/T):
            for j in aff: ws[j]=new[j]
            cur+=d
            if cur>lb: lb,lk=cur,key[:]
        else: key[a],key[b]=key[b],key[a]
    out=[]
    for w in W:
        k=''.join(sorted(L[lk[c]] for c in w)); r=ms.get(k)
        out.append(r[1] if r else k.lower())
    print(f'{lb:8.2f}',' '.join(out)); sys.stdout.flush()
    if lb>best[0]: best=(lb,lk[:])
lk=best[1]
print('BEST',best[0],' '.join(f'{s}={L[lk[idx[s]]]}' for s in syms))
