import sys;sys.path.insert(0,'.')
import lm, numpy as np, collections
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct]); n=len(C)
# Kasiski
for L in (3,4,5):
    d=collections.defaultdict(list)
    for i in range(n-L+1): d[ct[i:i+L]].append(i)
    print(L,{k:v for k,v in d.items() if len(v)>1})
# doubled letters / coincidences at lag
for lag in range(1,30):
    print(lag,int((C[lag:]==C[:-lag]).sum()),end='; ')
print()
res=[]
I=np.arange(n)
for a in range(26):
  for b in range(26):
    for mode in ('v','b'):
      K=(a*I+b)%26
      P=(C-K)%26 if mode=='v' else (K-C)%26
      res.append((lm.score_arr(P)/(n-3),'lin',a,b,mode))
      K=(a*I*I+b*I)%26
      P=(C-K)%26 if mode=='v' else (K-C)%26
      res.append((lm.score_arr(P)/(n-3),'quad',a,b,mode))
# fibonacci-like
for a in range(26):
  for b in range(26):
    f=[a,b]
    while len(f)<n: f.append((f[-1]+f[-2])%26)
    K=np.array(f)
    for mode in ('v','b'):
      P=(C-K)%26 if mode=='v' else (K-C)%26
      res.append((lm.score_arr(P)/(n-3),'fib',a,b,mode))
# triangular / primes offsets
pr=[p for p in range(2,2000) if all(p%q for q in range(2,int(p**.5)+1))][:n]
for name,seq in [('tri',[i*(i+1)//2 for i in range(n)]),('prime',pr),('sq',[i*i for i in range(n)])]:
  for b in range(26):
    K=(np.array(seq)+b)%26
    for mode in ('v','b'):
      P=(C-K)%26 if mode=='v' else (K-C)%26
      res.append((lm.score_arr(P)/(n-3),name,b,0,mode))
res.sort(key=lambda r:-r[0])
for r in res[:6]: print(r)
