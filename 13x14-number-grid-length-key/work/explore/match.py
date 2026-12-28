import json
C=json.load(open('consts.json'))
G=[l.split() for l in open('grid.txt')]
rows=[''.join(r) for r in G]
for i,r in enumerate(rows):
    best=[]
    for k,s in C.items():
        for off in range(0,200):
            seg=s[off:off+13]
            m=sum(a==b for a,b in zip(r,seg))
            best.append((m,k,off,seg))
    best.sort(reverse=True)
    print(i+1,r,best[:3])
