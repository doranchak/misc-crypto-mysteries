import numpy as np, re, sys
L4 = np.load('la4.npy')
k = np.array([0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10])
def sc(a):
    return float(L4[a[:-3],a[1:-2],a[2:-1],a[3:]].mean())
def kwal(w, mode):
    seen=[]
    for c in w:
        if c not in seen: seen.append(c)
    rest=[c for c in range(26) if c not in seen]
    if mode==1 and seen:
        rest=[c for c in rest if c>seen[-1]]+[c for c in rest if c<seen[-1]]
    return np.array(seen+rest)
phr = [l.strip() for l in open('phrases_all.txt') if l.strip()]
A = lambda s: np.array([ord(c)-97 for c in re.sub('[^a-z]','',s)])
# calibration
pts=[A(p) for p in phr if len(re.sub('[^a-z]','',p))>=36]
print('latin phrase self-score sample', np.mean([sc(p[:36]) for p in pts[:200]]) if pts else None)
rng=np.random.default_rng(1); print('random', np.mean([sc(rng.integers(0,26,36)) for _ in range(200)]))
res2=[]; res1=[]
for p in phr:
    a=A(p)
    if len(a)==0: continue
    for mode in (0,1):
        K=kwal(list(a),mode)
        for s in (1,-1):
            for r in range(26):
                q=K[(s*k+r)%26]; res2.append((sc(q),p,mode,s,r,''.join(chr(97+x) for x in q)))
    if 36%len(a)==0:
        rep=np.tile(a,36//len(a))
        for s in (1,-1):
            for t in (1,-1):
                for c in range(26):
                    rem=(s*k-t*rep+c)%26; res1.append((sc(rem),p,s,t,c,''.join(chr(97+x) for x in rem)))
for name,res in (('M2 keyed-position',res2),('M1 sum',res1)):
    res.sort(reverse=True); print('==',name,len(res))
    for x in res[:12]: print('%.3f'%x[0], x[1:])
