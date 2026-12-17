# alternative letter extractions for parts 2/3, each tried with full-dictionary periodic keys (vig/beau/var); scores+keys only
import sys; sys.path.insert(0,'.')
from common import *
import numpy as np
from collections import Counter
parts=load_parts()
def ic(s):
    c=Counter(s);n=len(s); return sum(v*(v-1) for v in c.values())/(n*(n-1))
ex={'first':lambda w:w[0],'last':lambda w:w[-1],'second':lambda w:w[1] if len(w)>1 else w[0],
    'penult':lambda w:w[-2] if len(w)>1 else w[0],'mid':lambda w:w[len(w)//2],'len':lambda w:chr(96+len(w)%26 or 26)}
words=set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha())
words|=set(l.split()[0].upper() for l in open('count_1w_top50k.txt') if l.split()[0].isalpha())
words=sorted(w for w in words if 2<=len(w)<=20)
K={w:toidx(w) for w in words}
for pi in (1,2):
  for name,f in ex.items():
    s=''.join(f(w.replace('-','')) for w in parts[pi]).upper()
    c=toidx(s); n=len(c); res=[]
    for w,kk in K.items():
        k=np.resize(kk,n)
        for m,p in (('vig',(c-k)%26),('beau',(k-c)%26),('var',(c+k)%26)):
            idx=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]
            res.append((float(Q[idx].mean()),m,w))
    res.sort(reverse=True)
    print(pi+1,name,s,'IC=%.3f'%ic(s),[(round(a,2),m,w) for a,m,w in res[:4]],flush=True)
