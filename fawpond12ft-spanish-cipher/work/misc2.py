import sys;sys.path.insert(0,'.')
import lm, numpy as np, itertools, math, random
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct]); n=len(C)
t=lm.norm(open('dl/quijote.txt',encoding='utf-8').read())
f=np.array([t.count(chr(65+i)) for i in range(26)],float);f/=f.sum(); logf=np.log(f+1e-6)
# Hill 3x3 with A=1..Z=26 numbering
blocks=((C+1)%26)[:].reshape(-1,3)
rows=np.array([r for r in itertools.product(range(26),repeat=3) if math.gcd(math.gcd(*r),26)==1])
P=((rows@blocks.T)-1)%26
sc=logf[P].sum(1)
print('Hill A=1 top row scores',[round(float(x),1) for x in np.sort(sc)[::-1][:5]],' (Spanish ~ -114.7, null ~ -130)')
# Vigenere mod 27 with Spanish alphabet (N-tilde at 14); ct has no N-tilde
A27='ABCDEFGHIJKLMNÑOPQRSTUVWXYZ'
C27=np.array([A27.index(c) for c in ct])
def to26(p):  # map back to 26 for scoring (Ñ->N)
    s=''.join(A27[x] for x in p).replace('Ñ','N'); return np.array([ord(c)-65 for c in s])
best=[]
random.seed(3)
for mode in ('vig','beau'):
  for p in range(1,31):
    bs=-1e9
    for r in range(4):
        key=[random.randrange(27) for _ in range(p)]
        def d(key):
            K=np.array([key[i%p] for i in range(n)])
            return to26((C27-K)%27 if mode=='vig' else (K-C27)%27)
        s=lm.score_arr(d(key));imp=True
        while imp:
            imp=False
            for i in range(p):
                for v in range(27):
                    if v==key[i]:continue
                    k2=key[:];k2[i]=v;s2=lm.score_arr(d(k2))
                    if s2>s:s,key,imp=s2,k2,True
        bs=max(bs,s)
    best.append((round(bs/(n-3),3),mode,p))
best.sort(reverse=True);print('mod27 top',best[:5])
