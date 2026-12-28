import numpy as np, re
L4 = np.load('la4.npy')
k = np.array([0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10])
sc=lambda a: float(L4[a[:-3],a[1:-2],a[2:-1],a[3:]].mean())
A = lambda s: np.array([ord(c)-97 for c in re.sub('[^a-z]','',s)])
phr=[l.strip() for l in open('phrases_all.txt') if l.strip()]
arrs={p:A(p) for p in phr if len(A(p))>0}
P36=[p for p,a in arrs.items() if len(a)==36]
print(len(P36),'phrases of exactly 36 letters'); print(P36[:40])
def blk(a): return np.resize(a,36)
hits=[]; res=[]
for p in P36:
    a=arrs[p]
    for s in (1,-1):
        for t in (1,-1):
            rem=(s*k-t*a)%26
            for q,b in arrs.items():
                d=(rem-blk(b))%26
                if len(set(d))<=3: hits.append((len(set(d)),p,q,s,t))
            for c in range(26): res.append((sc((rem+c)%26),p,s,t,c,''.join(chr(97+x) for x in (rem+c)%26)))
print('near-exact pair hits',sorted(hits)[:10])
res.sort(reverse=True)
for x in res[:10]: print('%.3f'%x[0],x[1:])
