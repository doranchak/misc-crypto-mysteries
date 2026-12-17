# battery of classical ciphers with candidate keywords on parts 2 and 3; prints scores + cipher/key only
import sys,itertools; sys.path.insert(0,'.')
from common import *
import numpy as np
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
KEYS='BEARSKIN BLOODYGUARDSMAN GUARDSMAN REVENGE VENGEANCE INITIALSINONE ENONISLAITINI VIGENERE SHERLOCK WATSON JOHNWATSON SHERLOCKHOLMES BAINBRIDGE AFGHANISTAN RACHE MAYFLYMAN SHOLTO DEERSTALKER WELLINGTON THESIGNOFTHREE SIGNOFTHREE HAT'.split()
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def kalpha(k,drop='J'):
    s=[]; 
    for ch in k+A:
        if ch==drop and drop: continue
        if ch not in s: s.append(ch)
    return ''.join(s)
def mono(c,k,inv):
    ka=kalpha(k,None)
    if inv: return ''.join(A[ka.index(x)] for x in c)
    return ''.join(ka[A.index(x)] for x in c)
def quag(c,k,ind,typ):
    ka=kalpha(k,None); out=[]
    for i,x in enumerate(c):
        sh=A.index(ind[i%len(ind)])
        if typ==1: # pt alphabet keyed, ct straight
            out.append(ka[(A.index(x)-sh)%26])
        elif typ==2:
            out.append(A[(ka.index(x)-sh)%26])
        else:
            out.append(ka[(ka.index(x)-sh)%26])
    return ''.join(out)
def playfair_dec(c,k):
    c=c.replace('J','I')
    if len(c)%2: return None
    sq=kalpha(k,'J'); pos={ch:(i//5,i%5) for i,ch in enumerate(sq)}
    out=[]
    for i in range(0,len(c),2):
        a,b=c[i],c[i+1]
        if a==b: return None
        ra,ca=pos[a]; rb,cb=pos[b]
        if ra==rb: out+= [sq[ra*5+(ca-1)%5], sq[rb*5+(cb-1)%5]]
        elif ca==cb: out+= [sq[((ra-1)%5)*5+ca], sq[((rb-1)%5)*5+cb]]
        else: out+= [sq[ra*5+cb], sq[rb*5+ca]]
    return ''.join(out)
def bifid_dec(c,k,period):
    c=c.replace('J','I'); sq=kalpha(k,'J'); pos={ch:(i//5,i%5) for i,ch in enumerate(sq)}
    out=[]
    for s in range(0,len(c),period):
        blk=c[s:s+period]; coords=[]
        for ch in blk: coords+=list(pos[ch])
        n=len(blk); rows=coords[:n]; cols=coords[n:]
        out+= [sq[r*5+cc] for r,cc in zip(rows,cols)]
    return ''.join(out)
def columnar_dec(c,k):
    n=len(c); L=len(k); order=sorted(range(L),key=lambda i:(k[i],i))
    rows=-(-n//L); full=n%L or L
    colLens=[rows if i<full else rows-1 for i in range(L)]
    cols={}; p=0
    for i in order: cols[i]=c[p:p+colLens[i]]; p+=colLens[i]
    return ''.join(cols[j][r] for r in range(rows) for j in range(L) if r<len(cols[j]))
def columnar_enc(c,k):
    L=len(k); order=sorted(range(L),key=lambda i:(k[i],i))
    return ''.join(c[i::L] for i in order)
res=[]
for pi in (1,2):
  c=P[pi]
  for k in KEYS:
    cands={'mono':mono(c,k,1),'monoinv':mono(c,k,0),'playfair':playfair_dec(c,k),'col_dec':columnar_dec(c,k),'col_enc':columnar_enc(c,k)}
    for per in (5,7,len(c)): cands['bifid%d'%per]=bifid_dec(c,k,per)
    for k2 in KEYS:
        for typ in (1,2,3): cands['quag%d/%s'%(typ,k2)]=quag(c,k,k2,typ)
        # columnar then vigenere and vice versa
        cands['col+vig/%s'%k2]=vdec(columnar_dec(c,k),k2)
        cands['vig+col/%s'%k2]=columnar_dec(vdec(c,k2),k)
    for name,p in cands.items():
        if p: res.append((qs(toidx(p)),pi+1,name,k))
res.sort(reverse=True)
for r in res[:15]: print(round(r[0],3),r[1:])
