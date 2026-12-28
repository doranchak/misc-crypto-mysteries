import numpy as np,re,glob
txt=''
for f in sorted(glob.glob('corp/pg*.txt')):
    s=open(f,encoding='utf-8',errors='ignore').read()
    a=s.find('*** START'); b=s.find('*** END')
    if a>0: s=s[s.find('\n',a):b]
    txt+=s+' '
txt+=open('en_corpus.txt').read()
txt=txt.upper().replace("’","").replace("'","")
txt=re.sub('[^A-Z]+',' ',txt)
print(len(txt))
V=27
s=np.frombuffer(txt.encode(),dtype=np.uint8).astype(np.int64)
s=np.where(s==32,26,s-65)
N=5
def counts(k):
    ids=np.zeros(len(s)-k+1,dtype=np.int64)
    for j in range(k): ids=ids*V+s[j:len(s)-k+1+j]
    return np.bincount(ids,minlength=V**k).astype(np.float64).reshape((V,)*k)
cs=[counts(k) for k in range(1,N+1)]
p1=(cs[0]+1)/(cs[0].sum()+V)
def cond(c):
    d=c.sum(axis=-1,keepdims=True); return np.where(d>0,c/np.maximum(d,1),1.0/V)
ps=[p1]+[cond(c) for c in cs[1:]]
lam=[0.05,0.1,0.2,0.3,0.35]
P=np.zeros((V,)*N)
for k in range(N):
    P=P+lam[k]*ps[k].reshape((1,)*(N-1-k)+ps[k].shape)
lp=np.log(P).astype(np.float32)
lp.tofile('lm5.bin'); print(lp.shape, lp.mean())
