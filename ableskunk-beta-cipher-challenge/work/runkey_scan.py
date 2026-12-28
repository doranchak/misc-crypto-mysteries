"""Running-key scan: key = every offset of a text; modes vig (p=c-k), beau (p=k-c), var (p=c+k).
Scores first W letters by quadgram mean, reports top hits."""
import sys, re, numpy as np
sys.path.insert(0,'.'); import lm
C=open('../src/ciphertext.txt').read().split('II.')[1].strip()
c=np.frombuffer(C.encode(),dtype=np.uint8).astype(np.int64)-65
def scan(keytext, W=80, top=5, label=''):
    k=np.frombuffer(re.sub('[^A-Z]','',keytext.upper()).encode(),dtype=np.uint8).astype(np.int64)-65
    N=len(k)-W
    out=[]
    for mode in ('vig','beau','var'):
        best=[]
        for s in range(0,N,200000):
            e=min(N,s+200000)
            idx=np.arange(s,e)[:,None]+np.arange(W)[None,:]
            K=k[idx]; cc=c[None,:W]
            P=(cc-K)%26 if mode=='vig' else (K-cc)%26 if mode=='beau' else (cc+K)%26
            qi=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
            sc=lm.Q[qi].mean(1)
            o=np.argsort(-sc)[:top]
            best+= [(sc[j],s+j) for j in o]
        best.sort(reverse=True)
        for sc,off in best[:top]: out.append((round(float(sc),3),mode,off,label))
    return out
if __name__=='__main__':
    t=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
    for r in scan(t,label=sys.argv[1].split('/')[-1]): print(r)
