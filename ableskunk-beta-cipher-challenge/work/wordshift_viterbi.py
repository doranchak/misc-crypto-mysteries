"""Viterbi decoder for 'Caesar shift changes at unknown points' (per-word Caesar with spaces removed).
State at position i = (s[i-2], s[i-1], s[i]) shifts; plaintext p = (c - s) mod 26 (mode vig) or (s - c) (beau).
Emission = conditional quadgram log P(p_i | p_{i-3..i-1}); switching shift costs `pen` (natural log).
Optionally restrict allowed shifts to a set."""
import sys, re, os, numpy as np
CORP='/private/tmp/claude-501/s/386591563603/scratchpad/corp'
CACHE='/private/tmp/claude-501/s/386591563603/scratchpad/cond4.npy'
def letters(t): return re.sub('[^A-Z]','',t.upper())
def build():
    txt=''
    for f in ['pg1342.txt','pg2701.txt','pg84.txt','pg98.txt','pg1661.txt','pg2600.txt','pg10.txt']:
        txt+=letters(open(os.path.join(CORP,f),encoding='utf-8',errors='ignore').read())
    a=np.frombuffer(txt.encode(),dtype=np.uint8).astype(np.int64)-65
    idx=((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    c4=np.bincount(idx,minlength=26**4).astype(float).reshape(26**3,26)+0.1
    cond=np.log(c4/c4.sum(1,keepdims=True))
    np.save(CACHE,cond); return cond
COND=np.load(CACHE) if os.path.exists(CACHE) else build()   # [ctx(abc), d]
def viterbi(C, pen=2.0, allowed=None, mode='vig'):
    c=np.array([ord(x)-65 for x in C]); n=len(c)
    S=np.arange(26) if allowed is None else np.array(sorted(allowed)); k=len(S)
    def plain(i,sidx): 
        s=S[sidx]; return (c[i]-s)%26 if mode=='vig' else (s-c[i])%26
    # state index (a,b,cc) over shift indices -> a*k*k+b*k+cc
    A,B,Cc=np.meshgrid(np.arange(k),np.arange(k),np.arange(k),indexing='ij')
    A=A.ravel();B=B.ravel();Cc=Cc.ravel()
    # init over first 3 letters: uniform-ish, penalties for switches, unigram ignored
    sw=(A!=B).astype(float)+(B!=Cc).astype(float)
    V=-pen*sw
    back=[]
    for i in range(3,n):
        p0=plain(i-3,A); p1=plain(i-2,B); p2=plain(i-1,Cc)
        ctx=(p0*26+p1)*26+p2              # depends on state (A,B,Cc) -> but we need ctx of letters i-3..i-1
        # new state (B,Cc,D): emission COND[ctx(p_{i-3},p_{i-2},p_{i-1}), p_i(D)]
        newV=np.full(k**3,-1e18); bp=np.zeros(k**3,dtype=np.int64)
        for d in range(k):
            pd=plain(i,np.array([d]))[0]
            cand=V+COND[ctx,pd]-pen*(Cc!=d)
            # group by (B,Cc): new index = B*k*k+Cc*k+d ; maximize over A
            cand2=cand.reshape(k,k*k)       # [A, (B,Cc)]
            am=cand2.argmax(0); mv=cand2.max(0)
            ni=np.arange(k*k)*k+d
            newV[ni]=mv; bp[ni]=am*k*k+np.arange(k*k)
        back.append(bp); V=newV
    st=int(V.argmax()); best=float(V.max())
    seq=[st]
    for bp in reversed(back):
        st=int(bp[st]); seq.append(st)
    seq=seq[::-1]
    shifts=[S[seq[0]//(k*k)], S[(seq[0]//k)%k]]+[S[s%k] for s in seq]
    shifts=shifts[:n]
    P=''.join(chr((c[i]-shifts[i])%26+65) if mode=='vig' else chr((shifts[i]-c[i])%26+65) for i in range(n))
    return best, shifts, P
def runs(sh):
    out=[];cur=sh[0];l=0
    for s in sh:
        if s==cur: l+=1
        else: out.append((cur,l));cur=s;l=1
    out.append((cur,l)); return out
