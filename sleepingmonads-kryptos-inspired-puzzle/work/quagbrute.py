# For each dictionary keyword K, Quagmire I/II/III decryption of a periodic ciphertext with per-column best shift (unigram loglik)
import sys, numpy as np
sys.path.insert(0, '.')
from solved import *
from ngram import score
EN=np.array([8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074]); LP=np.log(EN/EN.sum())
c = CHUNKS[int(sys.argv[1])]; per = int(sys.argv[2])
words=set()
for f in ['/Users/doranchak/projects/github/standup5x5/words_alpha.txt','/usr/share/dict/words']:
    for w in open(f):
        w=w.strip().upper()
        if w.isalpha() and 3<=len(w)<=16: words.add(w)
words=sorted(words)
def keyed(k):
    s=[]
    for ch in k+A:
        if ch not in s: s.append(ch)
    return s
cnt=np.zeros((per,26))
for i,ch in enumerate(c): cnt[i%per, ord(ch)-65]+=1
I26=np.arange(26)
res=[]
B=20000
for b0 in range(0,len(words),B):
    ws=words[b0:b0+B]
    K=np.array([[ord(x)-65 for x in keyed(w)] for w in ws])  # (n,26)
    Kinv=np.argsort(K,axis=1)
    n=len(ws)
    for typ in (1,2,3):
        # plaintext index for cipher letter x and shift s:
        # Q1: P=K, C=A: p = K[(x - s)%26]
        # Q2: P=A, C=K: p = (Kinv[x] - s)%26
        # Q3: P=C=K: p = K[(Kinv[x]-s)%26]
        tot=np.zeros(n)
        for s_ in range(1):
            pass
        best=np.zeros((n,per))
        for s in range(26):
            if typ==1: pidx=K[:, (I26 - s) % 26]
            elif typ==2: pidx=(Kinv - s) % 26
            else: pidx=np.take_along_axis(K, (Kinv - s) % 26, axis=1)
            ll=LP[pidx]  # (n,26) loglik of plaintext for each cipher letter
            sc=ll @ cnt.T  # (n,per)
            best=np.maximum(best, sc) if s else sc
        tot=best.sum(1)
        for j in np.argsort(-tot)[:20]: res.append((tot[j], typ, ws[j]))
res.sort(reverse=True)
# rescore top with 5-grams
out=[]
for tot,typ,w in res[:400]:
    K=keyed(w); Kinv=[K.index(x) for x in A]
    sh=[]
    for col in range(per):
        bs=None
        for s in range(26):
            if typ==1: f=lambda x: K[(A.index(x)-s)%26]
            elif typ==2: f=lambda x: A[(Kinv[A.index(x)]-s)%26]
            else: f=lambda x: K[(Kinv[A.index(x)]-s)%26]
            v=sum(LP[ord(f(x))-65] for x in c[col::per])
            if bs is None or v>bs[0]: bs=(v,s)
        sh.append(bs[1])
    def dec(i,x):
        s=sh[i%per]
        if typ==1: return K[(A.index(x)-s)%26]
        if typ==2: return A[(Kinv[A.index(x)]-s)%26]
        return K[(Kinv[A.index(x)]-s)%26]
    p=''.join(dec(i,x) for i,x in enumerate(c))
    out.append((score(p),typ,w,sh,p[:90]))
out.sort(reverse=True)
for o in out[:15]: print(round(o[0],1),o[1:])
