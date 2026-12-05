import sys;sys.path.insert(0,'.')
import lm, numpy as np
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct]); n=len(C)
q=open('dl/quijote.txt',encoding='utf-8').read(); a=q.find('*** START'); b=q.find('*** END')
T=np.frombuffer(lm.norm(q[a:b]).encode(),dtype=np.uint8).astype(np.int64)-65
m=len(T)-n
from numpy.lib.stride_tricks import sliding_window_view
W=sliding_window_view(T,n)  # m x n
best=[]
for mode in ('vig','beau','var'):
    for start in range(0,len(W),200000):
        K=W[start:start+200000]
        P=(C-K)%26 if mode=='vig' else ((K-C)%26 if mode=='beau' else (C+K)%26)
        idx=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
        s=lm.Q[idx].mean(1)
        i=int(np.argmax(s)); best.append((float(s[i]),mode,start+i))
best.sort(reverse=True); print(best[:3])
