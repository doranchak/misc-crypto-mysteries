import numpy as np, re
L4 = np.load('la4.npy')
k = np.array([0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10])
sc=lambda a: float(L4[a[:-3],a[1:-2],a[2:-1],a[3:]].mean())
A = lambda s: np.array([ord(c)-97 for c in re.sub('[^a-z]','',s)])
phr=sorted(set(l.strip() for l in open('phrases_all.txt') if l.strip()))
res=[]
for p in phr:
    a=A(p)
    if len(a)==0: continue
    b=np.resize(a,36)
    for s in (1,-1):
        for t in (1,-1):
            rem=(s*k-t*b)%26
            for c in range(26):
                r=(rem+c)%26; res.append((sc(r),p,s,t,c,''.join(chr(97+x) for x in r)))
res.sort(reverse=True)
for x in res[:25]: print('%.3f'%x[0],x[1:])
