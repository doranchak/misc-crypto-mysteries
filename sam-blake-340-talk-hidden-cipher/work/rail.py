import sys; sys.path.insert(0,'.')
from score import sc, CT
n=len(CT)
res=[]
for k in range(2,80):
    cyc=2*(k-1)
    for off in range(cyc):
        rails=[ (k-1)-abs((i+off)%cyc-(k-1)) for i in range(n)]
        order=sorted(range(n),key=lambda i:(rails[i],i))
        # decrypt: CT read rail by rail
        pt=['']*n
        for j,i in enumerate(order): pt[i]=CT[j]
        p=''.join(pt); res.append((sc(p),k,off,'dec',p))
        # encrypt direction
        e=''.join(CT[i] for i in order); res.append((sc(e),k,off,'enc',e))
res.sort(reverse=True)
for r in res[:8]: print(round(r[0],3),r[1:4],r[4][:80])
