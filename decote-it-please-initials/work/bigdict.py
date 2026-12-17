# periodic Vigenere/Beaufort/variant with every word in /usr/share/dict/words (+ top50k); vectorised; scores+keys only
import sys; sys.path.insert(0,'.')
from common import *
import numpy as np
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
words=set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha())
words|=set(l.split()[0].upper() for l in open('count_1w_top50k.txt') if l.split()[0].isalpha())
words=sorted(w for w in words if 2<=len(w)<=20)
print(len(words),'keys')
targets={'p1':P[0],'p2':P[1],'p3':P[2]}
for name,ct in targets.items():
  for rev in (0,1):
    c=toidx(ct[::-1] if rev else ct); n=len(c)
    res=[]
    for w in words:
        k=np.resize(toidx(w),n)
        for m,p in (('vig',(c-k)%26),('beau',(k-c)%26),('var',(c+k)%26)):
            idx=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]
            res.append((float(Q[idx].mean()),m,w))
    res.sort(reverse=True)
    print(name,'rev' if rev else 'fwd',[(round(s,3),m,k) for s,m,k in res[:8]],flush=True)
