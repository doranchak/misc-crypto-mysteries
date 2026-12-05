import sys;sys.path.insert(0,'.')
import lm, numpy as np, itertools, math, unicodedata
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
A27='ABCDEFGHIJKLMNÑOPQRSTUVWXYZ'
q=open('dl/quijote.txt',encoding='utf-8').read().upper()
# 27-letter freq keeping Ñ
s=''.join(ch for ch in unicodedata.normalize('NFC',q) if ch in A27 or ch in 'ÁÉÍÓÚÜ')
s=s.translate(str.maketrans('ÁÉÍÓÚÜ','AEIOUU'))
f27=np.array([s.count(c) for c in A27],float);f27/=f27.sum();lf27=np.log(f27+1e-6)
t=lm.norm(q);f=np.array([t.count(chr(65+i)) for i in range(26)],float);f/=f.sum();lf=np.log(f+1e-6)
rng=np.random.default_rng(0)
def rowattack(Cnum,m,mod,lf,offset=0):
    nb=len(Cnum)//m
    B=np.array(Cnum[:nb*m]).reshape(-1,m)
    rows=np.array([r for r in itertools.product(range(mod),repeat=m) if math.gcd(math.gcd(*r) if m>1 else r[0],mod)==1])
    P=(rows@B.T-offset)%mod
    sc=lf[P].sum(1)
    return np.sort(sc)[::-1][:3], (lf27 if mod==27 else lf)@ (f27 if mod==27 else f)*nb
print('--- Hill 3x3 mod 27')
for nset in [(),(0,),(1,),(0,1)]:
    s=list(ct); npos=[i for i,c in enumerate(s) if c=='N']
    for j in nset: s[npos[j]]='Ñ'
    Cn=[A27.index(c) for c in s]
    for off,name in [(0,'A=0'),(1,'A=1')]:
        Cx=[(c+off)%27 for c in Cn]
        top,exp=rowattack(Cx,3,27,lf27,off)
        nulls=[rowattack(list(rng.permutation(Cx)),3,27,lf27,off)[0][0] for _ in range(2)]
        print(nset,name,'top',np.round(top,1),'expected',round(exp,1),'null',np.round(nulls,1))
print('--- Hill 2x2 mod 26 with one letter dropped')
C=[ord(c)-65 for c in ct]
best=[]
for k in range(len(C)):
    Ck=C[:k]+C[k+1:]
    top,exp=rowattack(Ck,2,26,lf)
    best.append((top[0],k))
best.sort(reverse=True); print('best drops',[(round(a,1),k) for a,k in best[:5]],'expected Spanish',round(exp,1))
nulls=[rowattack(list(rng.permutation(C[:-1])),2,26,lf)[0][0] for _ in range(20)]
print('null max over 20 shuffles',round(max(nulls),1),'mean',round(np.mean(nulls),1))
