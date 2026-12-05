import sys; sys.path.insert(0,'.')
from common import *
from fastsolve import climb
W=int(sys.argv[1]); rng=np.random.default_rng(7)
ms=range(3,13)
out=[]
# null from shuffled ciphertext
null={m:[] for m in ms}
for t in range(30):
    seg=rng.permutation(A)[:W]
    for m in ms: null[m].append(climb(seg,m,rng)[0])
mu={m:np.mean(null[m]) for m in ms}; sd={m:np.std(null[m]) for m in ms}
print('null',{m:(round(mu[m],3),round(sd[m],3)) for m in ms})
for s in range(0,448-W+1):
    seg=A[s:s+W]
    for m in ms:
        sc,key=climb(seg,m,rng)
        z=(sc-mu[m])/sd[m]
        out.append((z,sc,s,m,''.join(chr(k+65) for k in key)))
import pickle; pickle.dump((out,mu,sd),open(f'scan_{W}.pkl','wb'))
out.sort(reverse=True)
for o in out[:40]: print(round(o[0],2),round(o[1],3),o[2],o[3],o[4])
