"""DP segmentation: each segment = English letters under one Caesar shift (unigram log-likelihood, best shift),
penalty per segment. Detects 'transposition columns of a periodic Vigenere' (each column monoalphabetic Caesar)."""
import sys, numpy as np, random
EN=np.array([8.17,1.49,2.78,4.25,12.7,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.1,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07])/100
LE=np.log(EN)
UNI=np.log(1/26)
def run(C,pen=8.0,minlen=8,mode='vig'):
    c=np.array([ord(x)-65 for x in C]); n=len(c)
    # gain[s][i] = log P_eng(plain) - log(1/26) for shift s at position i
    G=np.zeros((26,n))
    for s in range(26):
        p=(c-s)%26 if mode=='vig' else (s-c)%26
        G[s]=LE[p]-UNI
    cum=np.concatenate([np.zeros((26,1)),np.cumsum(G,1)],1)
    best=np.full(n+1,-1e18); bp=np.zeros(n+1,dtype=int); bs=np.zeros(n+1,dtype=int); best[0]=0
    for j in range(minlen,n+1):
        i=np.arange(0,j-minlen+1)
        seg=cum[:,j][:,None]-cum[:,i]          # 26 x len(i)
        sm=seg.max(0); sa=seg.argmax(0)
        v=best[i]+sm-pen
        k=v.argmax(); best[j]=v[k]; bp[j]=i[k]; bs[j]=sa[k]
    segs=[];j=n
    while j>0: segs.append((bp[j],j,int(bs[j]))); j=bp[j]
    return best[n], segs[::-1]
if __name__=='__main__':
    C=open('../src/ciphertext.txt').read().split('II.')[1].strip()
    for mode in ('vig','beau'):
        for pen in (5,10,15):
            s,segs=run(C,pen,mode=mode)
            nulls=[]
            for t in range(20):
                l=list(C); random.seed(t); random.shuffle(l); nulls.append(run(''.join(l),pen,mode=mode)[0])
            print(mode,pen,round(s,1),'null mean',round(np.mean(nulls),1),'sd',round(np.std(nulls),1),'max',round(max(nulls),1),len(segs),[(a,b,chr(65+k)) for a,b,k in segs])
