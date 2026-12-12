import sys;sys.path.insert(0,'.')
from common import *
import itertools
def rotate(s,w,cw=True):
    h=len(s)//w
    g=[s[r*w:(r+1)*w] for r in range(h)]
    if cw: # rotate grid 90 cw: new rows = old columns read bottom-to-top
        return ''.join(''.join(g[h-1-r][k] for r in range(h)) for k in range(w))
    else:
        return ''.join(''.join(g[r][w-1-k] for r in range(h)) for k in range(w))
def ops(s):
    n=len(s)
    divs=[d for d in range(2,n) if n%d==0]
    return divs
if __name__=='__main__':
    # check on K3
    i=int(sys.argv[1]); c=ct(i); n=len(c)
    divs=ops(c); res=[]
    for a in divs:
        for d1 in (True,False):
            s1=rotate(c,a,d1); res.append((qs(s1),f'{a}{"cw" if d1 else "ccw"}',s1))
            for b in divs:
                for d2 in (True,False):
                    s2=rotate(s1,b,d2); res.append((qs(s2),f'{a}{"cw" if d1 else "ccw"} {b}{"cw" if d2 else "ccw"}',s2))
    res.sort(reverse=True)
    for r in res[:8]: print(round(r[0],3),r[1],r[2][:80])
