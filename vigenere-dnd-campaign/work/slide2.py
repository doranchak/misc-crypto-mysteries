import sys; sys.path.insert(0,'.')
from common import *
W=int(sys.argv[1]); MAXL=int(sys.argv[2])
Q2=Q.copy()
# quadgrams that are only Z/Q get good score; quadgrams with letters + trailing/leading Z/Q run get moderate
import itertools
L=[chr(65+i) for i in range(26)]
for i in range(26**4):
    a=[(i//26**3)%26,(i//26**2)%26,(i//26)%26,i%26]
    zq=[x in (25,16) for x in a]
    if all(zq): Q2[i]=-3.0
    elif any(zq):
        # allow pattern letters... then ZQ run (boundary) only if ZQ contiguous at one end
        s=''.join('1' if z else '0' for z in zq)
        if s in ('0001','0011','0111','1000','1100','1110') and not (a[0]==16 and a[1]==20):
            Q2[i]=-3.6
np.save('quad_zq.npy',Q2)
words=set()
for f in ['/usr/share/dict/web2','/usr/share/dict/propernames']:
    for w in open(f):
        w=w.strip().upper()
        if w.isalpha() and 3<=len(w)<=MAXL: words.add(w)
words=sorted(words)
by={}
for w in words: by.setdefault(len(w),[]).append(w)
n=len(A); best=[]
for m,ws in by.items():
    K=np.array([[ord(ch)-65 for ch in w] for w in ws])
    KT=K[:,np.arange(W)%m]
    for s in range(n-W+1):
        P=(A[s:s+W][None,:]-KT)%26
        k=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
        sc=Q2[k].mean(1)
        for t in np.argsort(-sc)[:2]: best.append((float(sc[t]),s,ws[t]))
best.sort(reverse=True)
import pickle; pickle.dump(best,open(f'slide2_{W}_{MAXL}.pkl','wb'))
for sc,s,w in best[:60]: print(round(sc,3),s,w,dec(CT[s:s+W+6],w))
