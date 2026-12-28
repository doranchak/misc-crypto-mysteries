import numpy as np, itertools, string
L4 = np.load('la4.npy')
k = np.array([0,5,16,4,16,0,18,18,12,13,14,7,21,22,19,4,2,8,1,18,23,6,16,12,6,5,7,10,17,13,12,23,17,1,11,10])
sc=lambda a: float(L4[a[:-3],a[1:-2],a[2:-1],a[3:]].mean())
U=string.ascii_lowercase
res=[]
for n in (24,25,26):
    for rem in itertools.combinations(U,26-n):
        al=[c for c in U if c not in rem]
        for s in (1,-1):
            for c in range(26):
                v=(s*k+c)%26
                if v.max()>=n: continue
                q=np.array([ord(al[x])-97 for x in v])
                res.append((sc(q),''.join(rem),s,c,''.join(al[x] for x in v)))
res.sort(reverse=True)
for x in res[:15]: print('%.3f'%x[0],x[1:])
