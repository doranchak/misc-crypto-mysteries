import sys; sys.path.insert(0,'.')
from common import *
from fast5 import climb5
rng=np.random.default_rng(12)
mode=sys.argv[1]
X=(-A)%26 if mode=='beau' else A
ms=range(3,11) if mode=='beau' else range(11,21)
out=[]
for s in range(0,448-24+1, 1 if mode=='beau' else 2):
    for m in ms:
        W=(24 if m<=6 else 32) if mode=='beau' else 48
        if s+W>448: continue
        sc,key=climb5(X[s:s+W],m,rng,restarts=5)
        out.append((sc,s,m,W,''.join(chr(k+65) for k in key)))
# null
nul=[]
for t in range(20):
    seg=rng.permutation(X)
    for m in ms:
        W=(24 if m<=6 else 32) if mode=='beau' else 48
        nul.append((m,climb5(seg[:W],m,rng,restarts=5)[0]))
import pickle; pickle.dump((out,nul),open(f'scan5_{mode}.pkl','wb'))
nm={}
for m,v in nul: nm.setdefault(m,[]).append(v)
print('null max',{m:round(max(v),1) for m,v in nm.items()})
out.sort(reverse=True)
for o in out[:25]: print(round(o[0],1),o[1:])
