import sys;sys.path.insert(0,'.')
import lm, numpy as np, random, itertools, math
q=open('dl/quijote.txt',encoding='utf-8').read();a=q.find('*** START')
rng=random.Random(11)
T=lm.norm(q[a+500000:a+502000])[:123]
P=np.array([ord(c)-65 for c in T]); n=len(P); I=np.arange(n)
print('plain score',round(lm.score_arr(P)/(n-3),3))
# Vigenere period 9
key=[rng.randrange(26) for _ in range(9)]
Cv=(P+np.array(key)[I%9])%26
src=open('vig.py').read().split("random.seed(1)")[0].replace("ct=''.join(c for c in open('ct.txt').read() if c.isalpha())","ct='"+''.join(chr(65+x) for x in Cv)+"'")
g={};exec(src,g);random.seed(1)
s,k=g['solve'](9,'vig',6);print('vig9 control',round(s/(n-3),3),'key ok',k==key)
# autokey primer 8
key=[rng.randrange(26) for _ in range(8)];Ca=[]
for i in range(n): Ca.append((P[i]+(key[i] if i<8 else P[i-8]))%26)
src=open('autokey.py').read().split("random.seed(2)")[0].replace("ct=''.join(c for c in open('ct.txt').read() if c.isalpha())","ct='"+''.join(chr(65+x) for x in Ca)+"'")
g={};exec(src,g);random.seed(2)
s,k=g['solve'](8,'pvig',6);print('autokey8 control',round(s/(n-3),3),'key ok',k==key)
# Hill 3x3
while True:
    M=np.array([[rng.randrange(26) for _ in range(3)] for _ in range(3)])
    d=int(round(np.linalg.det(M)))%26
    if d%2 and d%13: break
Ch=(M@P.reshape(-1,3).T).T.reshape(-1)%26
t=lm.norm(q);f=np.array([t.count(chr(65+i)) for i in range(26)],float);f/=f.sum();lf=np.log(f+1e-6)
rows=np.array([r for r in itertools.product(range(26),repeat=3) if math.gcd(math.gcd(*r),26)==1])
sc=lf[(rows@Ch.reshape(-1,3).T)%26].sum(1)
print('hill3 control top row scores',np.round(np.sort(sc)[::-1][:4],1))
