import sys,re; sys.path.insert(0,'.')
from common import *
from collections import Counter
FZ=np.load('F5zq.npy')
txt=open('/Users/doranchak/projects/github/misc-crypto-mysteries/tibia-469-language/work/en_corpus.txt').read().upper()
wc=Counter(re.findall(r'[A-Z]+',txt))
N=int(sys.argv[2])
top=[w for w,_ in wc.most_common(N+50) if len(w)>=2 or w in('A','I')][:N]
starts=[int(x) for x in sys.argv[1].split(',')]
W=int(sys.argv[3])
mids=['','A','AND','OF','THE','IN','TO','OR']
pre=['','A','THE','MY','NO']
phr=set()
for a in top:
    for b in top:
        for m in mids:
            k=a+m+b
            if 5<=len(k)<=18: phr.add(k)
        for p in pre[1:]:
            k=p+a+b
            if 6<=len(k)<=18: phr.add(k)
phr=sorted(phr); print('phrases',len(phr),flush=True)
for s in starts:
    WW=min(W,448-s)
    seg=A[s:s+WW]
    best=[]
    CH=400000
    for c in range(0,len(phr),CH):
        chunk=phr[c:c+CH]
        K=np.array([[ord(ch[j%len(ch)])-65 for j in range(WW)] for ch in chunk],dtype=np.int64)
        P=(seg[None,:]-K)%26
        k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
        sc=FZ[k].mean(1)
        for t in np.argsort(-sc)[:8]: best.append((float(sc[t]),chunk[t]))
    best.sort(reverse=True)
    print(s,WW,[(round(a,1),k) for a,k in best[:12]],flush=True)
