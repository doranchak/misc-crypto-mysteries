# autokey (plaintext-autokey and ciphertext-autokey) with dictionary primers; scores+keys only
import sys; sys.path.insert(0,'.')
from common import *
import numpy as np
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
words=set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha())
words|=set(l.split()[0].upper() for l in open('count_1w_top50k.txt') if l.split()[0].isalpha())
words=sorted(w for w in words if 2<=len(w)<=15)
def pauto(c,k,m):
    kk=list(k); out=[]
    for i,x in enumerate(c):
        p=(x-kk[i])%26 if m=='vig' else ((kk[i]-x)%26 if m=='beau' else (x+kk[i])%26)
        out.append(p); kk.append(p)
    return np.array(out)
def cauto(c,k,m):
    kk=list(k)+list(c); out=[]
    for i,x in enumerate(c):
        p=(x-kk[i])%26 if m=='vig' else ((kk[i]-x)%26 if m=='beau' else (x+kk[i])%26)
        out.append(p)
    return np.array(out)
for pi in (0,1,2):
  c=toidx(P[pi]); res=[]
  for w in words:
    k=list(toidx(w))
    for m in ('vig','beau','var'):
        res.append((qs(pauto(c,k,m)),'pauto-'+m,w))
        res.append((qs(cauto(c,k,m)),'cauto-'+m,w))
  res.sort(reverse=True)
  print(pi+1,[(round(s,3),m,k) for s,m,k in res[:8]],flush=True)
