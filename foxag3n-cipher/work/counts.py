import json, numpy as np
from scipy.optimize import lsq_linear
d=json.load(open('work/comps.json'))
rows=[];rhs=[];chars=sorted({ch for L in d for w in L['plain'] for ch in w})
for L in d:
    for w,cs in zip(L['plain'],L['words']):
        r=[w.count(ch) for ch in chars]; rows.append(r); rhs.append(len(cs))
A=np.array(rows,float);b=np.array(rhs,float)
res=lsq_linear(A,b,bounds=(0.5,8))
c=dict(zip(chars,np.round(res.x).astype(int)))
print(c)
print('residual', (A@np.array([c[ch] for ch in chars])-b))
print('rank',np.linalg.matrix_rank(A),len(chars))
