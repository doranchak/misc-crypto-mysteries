import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ngram, lm
L=ngram.build(5); O=4; M=26**O
def beam(C,mode,B=20000):
    n=len(C)
    # state: ctxP, ctxK (last up to 4 letters; we use full 4-letter ctx padded with start via unigram-ish: pad with 'E'? use 0 len handling by padding with letters 'A' is bad)
    # Start: no context -> use lower order by padding: we approximate with ctx of 'AAAA'?? Instead seed with all 26*26... simpler: pad context with ' ' is unavailable; use average over first 4 letters via unigram.
    uni=np.log(np.exp(L).mean(0))  # rough unigram
    cp=np.zeros(1,np.int64); ck=np.zeros(1,np.int64); sc=np.zeros(1,np.float32)
    back=[]
    for i in range(n):
        p=np.arange(26)
        if mode=='vig': k=(C[i]-p)%26
        elif mode=='beau': k=(C[i]+p)%26
        else: k=(p-C[i])%26
        if i<O:
            lp=uni[p][None,:]+uni[k][None,:]
        else:
            lp=L[cp][:,p]+L[ck][:,k]
        tot=(sc[:,None]+lp).ravel()
        ncp=((cp[:,None]*26+p[None,:])%M).ravel(); nck=((ck[:,None]*26+k[None,:])%M).ravel()
        parent=np.repeat(np.arange(len(sc)),26)
        # recombine identical (ncp,nck)
        key=ncp*M+nck
        order=np.lexsort((-tot,key))
        key_s=key[order]; first=np.ones(len(order),bool); first[1:]=key_s[1:]!=key_s[:-1]
        keep=order[first]
        if len(keep)>B: keep=keep[np.argpartition(-tot[keep],B)[:B]]
        cp,ck,sc=ncp[keep],nck[keep],tot[keep]
        back.append((parent[keep],(np.arange(26*len(parent)//26)%26 if False else None)))
        back[-1]=(parent[keep], (keep%26))
    j=int(np.argmax(sc)); P=[]
    for i in range(n-1,-1,-1):
        par,let=back[i]; P.append(int(let[j])); j=int(par[j])
    P=P[::-1]
    return float(sc.max())/n, P
def k_of(C,P,mode):
    return [ (c-p)%26 if mode=='vig' else ((c+p)%26 if mode=='beau' else (p-c)%26) for c,p in zip(C,P)]
if __name__=='__main__':
    mode=sys.argv[1]; s=sys.argv[2]; B=int(sys.argv[3]) if len(sys.argv)>3 else 20000
    C=np.array([ord(c)-65 for c in s])
    sc,P=beam(C,mode,B)
    K=k_of(C,P,mode)
    print(round(sc,3), ''.join(chr(65+x) for x in P), ''.join(chr(65+x) for x in K))
