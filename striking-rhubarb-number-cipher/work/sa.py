import sys, math, random, numpy as np
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lm import build
LP=build()
D=sys.path[0]  # expects count_1w.txt (norvig.com/ngrams) and ct.txt here
W=[l.split('\t') for l in open(D+'/count_1w.txt')][:20000]
DICT=set(w.encode() for w,c in W if (len(w)>1 or w in 'ai') and w.isalpha())
def ok(t,m):
    if m=='rev': return t[-1]!='0' and 1<=int(t[::-1])<=26
    if m=='rev9': return t!='0' and (len(t)==1 or t[-1] in '12')
    if m=='any2no0': return t!='0'
    if m=='a0': return str(int(t))==t and int(t)<=25
    if m=='pad': return (len(t)==1 and t!='0') or (len(t)==2 and (t[0]=='0' or 10<=int(t)<=26))
def toks(s,m):
    if not s: yield (); return
    for L in (1,2):
        if L<=len(s) and ok(s[:L],m):
            for r in toks(s[L:],m): yield (s[:L],)+r
class Problem:
    def __init__(self,ct,mode,revw=False,bonus=3.0,maxtok=5000):
        self.ct=ct; self.revw=revw; self.bonus=bonus
        tl=[list(toks(w,mode))[:maxtok] for w in ct]
        self.T=sorted(set(t for x in tl for tt in x for t in tt))
        ti={t:i for i,t in enumerate(self.T)}
        self.words=[]
        for x in tl:
            ml=max(len(tt) for tt in x)
            M=np.full((len(x),ml),-1,dtype=np.int64)
            for r,tt in enumerate(x):
                seq=[ti[t] for t in tt]
                if revw: seq=seq[::-1]
                M[r,:len(seq)]=seq
            self.words.append((M,x))
        self.tw=[[k for k,(M,x) in enumerate(self.words) if (M==i).any()] for i in range(len(self.T))]
    def wscore(self,k,key):
        M,x=self.words[k]
        L=np.where(M>=0,key[np.maximum(M,0)],0)   # letters 1..26, 0 pad
        n,ml=L.shape
        # build padded with 3 leading spaces and trailing space
        A=np.zeros((n,ml+4),dtype=np.int64); A[:,3:3+ml]=L
        # pad positions are 0 already = space; score up to first pad + one space
        lens=(M>=0).sum(1)
        idx=(((A[:,:-3]*27+A[:,1:-2])*27+A[:,2:-1])*27+A[:,3:])
        s=LP.ravel()[idx]
        mask=np.arange(ml+1)[None,:]<=lens[:,None]
        sc=(s*mask).sum(1)
        if self.bonus:
            for r in range(n):
                b=bytes((L[r,:lens[r]]+96).astype(np.uint8))
                if b in DICT: sc[r]+=self.bonus*len(b)**0.5
        j=int(np.argmax(sc)); return float(sc[j]),j
    def decode(self,key):
        out=[]
        for k in range(len(self.words)):
            s,j=self.wscore(k,key); M,x=self.words[k]
            seq=[t for t in M[j] if t>=0]
            out.append(''.join(chr(96+key[t]) for t in seq))
        return out
def anneal(P,iters,rnd,T0=4.0,T1=0.05):
    n=len(P.T)
    perm=list(range(1,27)); rnd.shuffle(perm)
    key=np.array(perm[:n]); spare=perm[n:]
    ws=[P.wscore(k,key)[0] for k in range(len(P.words))]
    cur=sum(ws); best=cur; bk=key.copy()
    for it in range(iters):
        T=T0*(T1/T0)**(it/iters)
        a=rnd.randrange(n)
        if spare and rnd.random()<0.3:
            si=rnd.randrange(len(spare)); old=key[a]; key[a]=spare[si]; spare[si]=old; ch=(a,); mv=('s',a,si,old)
        else:
            b=rnd.randrange(n)
            if a==b: continue
            key[a],key[b]=key[b],key[a]; ch=(a,b); mv=('w',a,b)
        aff=set(k for c in ch for k in P.tw[c])
        new_ws={k:P.wscore(k,key)[0] for k in aff}
        new=cur+sum(new_ws[k]-ws[k] for k in aff)
        if new>=cur or rnd.random()<math.exp((new-cur)/T):
            cur=new
            for k in aff: ws[k]=new_ws[k]
            if cur>best: best=cur; bk=key.copy()
        else:
            if mv[0]=='s': spare[mv[2]]=key[a]; key[a]=mv[3]
            else: key[a],key[b]=key[b],key[a]
    return best,bk
if __name__=='__main__':
    mode=sys.argv[1]; revw=sys.argv[2]=='revw'; restarts=int(sys.argv[3]); iters=int(sys.argv[4])
    ctf=sys.argv[5] if len(sys.argv)>5 else D+'/ct.txt'
    ct=open(ctf).read().split()
    P=Problem(ct,mode,revw)
    rnd=random.Random(int(sys.argv[6]) if len(sys.argv)>6 else 1)
    res=[]
    for r in range(restarts):
        b,k=anneal(P,iters,rnd)
        dec=P.decode(k)
        nd=sum(w.encode() in DICT for w in dec)
        res.append((b,nd,' '.join(dec)))
        print(round(b,1),'dictwords',nd,flush=True)
    res.sort(reverse=True)
    open(sys.argv[7] if len(sys.argv)>7 else 'sa_out.txt','w').write('\n'.join(f'{b:.1f} {nd} {s}' for b,nd,s in res))
