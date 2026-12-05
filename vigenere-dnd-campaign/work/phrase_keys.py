import sys,re; sys.path.insert(0,'.')
from common import *
from collections import Counter
FZ=np.load('F5zq.npy')
txt=open('/Users/doranchak/projects/github/misc-crypto-mysteries/tibia-469-language/work/en_corpus.txt').read().upper()
wc=Counter(re.findall(r'[A-Z]+',txt))
top=[w for w,_ in wc.most_common(6000) if len(w)>=2 or w in('A','I')][:int(sys.argv[2])]
starts=[int(x) for x in sys.argv[1].split(',')]
W=int(sys.argv[3]) if len(sys.argv)>3 else 20
phr=[]
for a in top:
    for b in top:
        k=a+b
        if 5<=len(k)<=16: phr.append(k)
        k='A'+a+b
        if 6<=len(k)<=16: phr.append(k)
phr=sorted(set(phr)); print('phrases',len(phr),flush=True)
Lmax=max(map(len,phr))
# key matrix tiled to W
K=np.zeros((len(phr),W),dtype=np.int64)
for i,p in enumerate(phr):
    a=[ord(c)-65 for c in p]; K[i]=[a[j%len(a)] for j in range(W)]
for s in starts:
    seg=A[s:s+W]
    best=[]
    CH=500000
    for c in range(0,len(phr),CH):
        P=(seg[None,:]-K[c:c+CH])%26
        k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
        sc=FZ[k].mean(1)
        for t in np.argsort(-sc)[:10]: best.append((float(sc[t]),phr[c+t]))
    best.sort(reverse=True)
    print(s,[(round(a,1),k) for a,k in best[:12]],flush=True)
