"""Shared fingerprint of a digit stream: how it relates to the number row, fixed-width structure, repeats."""
import collections, math, random
import numpy as np
FINGER = {1:('L',1),2:('L',2),3:('L',3),4:('L',4),5:('L',4),6:('R',4),7:('R',4),8:('R',3),9:('R',2),0:('R',1)}
def cls(x,y):
    if x==y: return 'same'
    (h1,f1),(h2,f2)=FINGER[x],FINGER[y]
    if h1==h2:
        if f1==f2: return 'samefinger'
        if abs(f1-f2)==1: return 'in' if f2>f1 else 'out'
        return 'skip'
    return 'mirror' if f1==f2 else 'cross'
CLS = [[cls(x,y) for y in range(10)] for x in range(10)]
def bigram(a):
    B=np.zeros((10,10)); np.add.at(B,(a[:-1],a[1:]),1); return B
def oe_class(B, cnt, n, name):
    E=np.outer(cnt,cnt)/n; o=e=0
    for x in range(10):
        for y in range(10):
            if CLS[x][y]==name: o+=B[x,y]; e+=E[x,y]
    return o/e if e else float('nan')
def phase_chi(a, p):
    T=np.zeros((p,10)); np.add.at(T,(np.arange(len(a))%p, a),1)
    R=T.sum(1,keepdims=True); C=T.sum(0,keepdims=True); E=R*C/T.sum()
    m=E>0; chi=((T-E)**2/np.where(m,E,1))[m].sum(); df=(p-1)*9
    return (chi-df)/math.sqrt(2*df)
def phase_bigram_mi(a, p):
    """mutual information between consecutive digits, per phase; returns max-min spread (bits)"""
    out=[]
    for ph in range(p):
        idx=np.arange(ph, len(a)-1, p)
        B=np.zeros((10,10)); np.add.at(B,(a[idx],a[idx+1]),1); P=B/B.sum()
        px=P.sum(1,keepdims=True); py=P.sum(0,keepdims=True)
        with np.errstate(divide='ignore',invalid='ignore'):
            mi=np.nansum(P*np.log2(P/(px*py)))
        out.append(mi)
    return max(out)-min(out)
def cond_entropy(s, k):
    c=collections.Counter(s[i:i+k+1] for i in range(len(s)-k)); ctx=collections.Counter()
    for g,v in c.items(): ctx[g[:-1]]+=v
    N=sum(c.values()); return -sum(v/N*math.log2(v/ctx[g[:-1]]) for g,v in c.items())
def repeats(s, L):
    c=collections.Counter(s[i:i+L] for i in range(len(s)-L+1)); return sum(v-1 for v in c.values() if v>1)
def longest_repeat(s):
    lo,hi=1,200
    def has(L):
        seen=set()
        for i in range(len(s)-L+1):
            g=s[i:i+L]
            if g in seen: return True
            seen.add(g)
        return False
    while lo<hi:
        mid=(lo+hi+1)//2
        if has(mid): lo=mid
        else: hi=mid-1
    return lo
def fingerprint(s):
    a=np.array([int(c) for c in s]); n=len(a); cnt=np.bincount(a,minlength=10).astype(float)
    B=bigram(a)
    f=collections.OrderedDict()
    f['n']=n
    f['IoC']=(cnt*(cnt-1)).sum()/(n*(n-1))
    f['doubles O/E']=oe_class(B,cnt,n,'same')
    f['mirror-finger O/E']=oe_class(B,cnt,n,'mirror')
    f['inward/outward roll']=oe_class(B,cnt,n,'in')/oe_class(B,cnt,n,'out')
    E=np.outer(cnt,cnt)/n
    f['numeric ±1 O/E']=sum(B[x,y] for x in range(10) for y in range(10) if abs(x-y)==1)/sum(E[x,y] for x in range(10) for y in range(10) if abs(x-y)==1)
    f['max phase z (p=2..8)']=max(phase_chi(a,p) for p in range(2,9))
    f['phase MI spread p=2 (mbit)']=1000*phase_bigram_mi(a,2)
    f['H(d|prev) bits']=cond_entropy(s,1)
    f['H(d|prev2) bits']=cond_entropy(s,2)
    f['repeated 10-grams']=repeats(s,10)
    f['longest repeat']=longest_repeat(s)
    return f
