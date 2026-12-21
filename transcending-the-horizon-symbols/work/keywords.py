import json, numpy as np
Q=np.load('work/quad_en.npy')
K=json.load(open('results/joint_keys.json'))
def sc(s):
    a=np.array([ord(c)-65 for c in s]); return Q[a[:-3]*17576+a[1:-2]*676+a[2:-1]*26+a[3:]].mean()
res=[]
for c in range(26):
  for sign in (1,-1):
    for k in K:
      key=K[k]; p=len(key)
      for r in range(p):
        s=''.join(chr(65+(sign*(x-c))%26) for x in key[r:]+key[:r])
        res.append((sc(s+s[:3]),c,sign,k,r,s))
res.sort(reverse=True)
for x in res[:15]: print(round(x[0],2),x[1:])
print('--- key letters looked up in mixed alphabet M')
M=np.load('results/joint_M.npy')
res=[]
for c in range(26):
  for sign in (1,-1):
    for k in K:
      key=K[k]; p=len(key)
      for r in range(p):
        s=''.join(chr(65+M[(sign*x+c)%26]) for x in key[r:]+key[:r])
        res.append((sc(s+s[:3]),c,sign,k,r,s))
res.sort(reverse=True)
for x in res[:15]: print(round(x[0],2),x[1:])
