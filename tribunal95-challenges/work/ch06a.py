import sys; sys.path.insert(0, sys.argv[1])
from common import qscore
s = 'uovyan-oasflditleaedeavenet.hiroshsttfbhogmfssefcpiaoiirvoaperempdiaseuwgnexenfhedsonoherad'
n = len(s); print(n)
def rf_dec(s, r, off=0):
    n=len(s); cyc=2*(r-1)
    pat=[((i+off)%cyc if (i+off)%cyc<r else cyc-(i+off)%cyc) for i in range(n)]
    order=sorted(range(n), key=lambda i:(pat[i],i))
    out=['']*n
    for c,i in zip(s,order): out[i]=c
    return ''.join(out)
res=[]
for r in range(2,15):
    for off in range(2*(r-1)):
        d=rf_dec(s,r,off); res.append((qscore(d),r,off,d))
res.sort(reverse=True)
for x in res[:5]: print(round(x[0],3),x[1],x[2],x[3])
