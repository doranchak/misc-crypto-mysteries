import sys; sys.path.insert(0,'.')
from common import *
from fast5 import climb5
rng=np.random.default_rng(11)
out=[]
for s in range(0,448-24+1):
    for m in range(3,11):
        W=24 if m<=6 else 32
        if s+W>448: continue
        sc,key=climb5(A[s:s+W],m,rng,restarts=6)
        out.append((sc,s,m,W,''.join(chr(k+65) for k in key)))
import pickle; pickle.dump(out,open('scan5.pkl','wb'))
out.sort(reverse=True)
for o in out[:50]: print(round(o[0],1),o[1:])
