"""4-column, 24-row grid; columns A=t[0:24], Z=t[68:92] full; X=t[24:b], Y=t[b:68] with gaps.
Beam search over rows choosing gap/letter for X and Y. Score = quadgram log-prob of row-major text."""
import sys,math
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import _q,FLOOR
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3
R=24
A=t[0:24];Z=t[68:92]
def inc(prev,add):
    s=0;txt=prev[-3:]+add
    for i in range(len(add)):
        j=len(prev[-3:])+i
        if j>=3: s+=_q.get(txt[j-3:j+1],FLOOR)
    return s
def solve(order,X,Y,beam=4000):
    cols={'A':A,'Z':Z,'X':X,'Y':Y}
    # state: (px,py,text) score
    states={(0,0):(0.0,'')}
    for r in range(R):
        new={}
        for (px,py),(sc,txt) in states.items():
            optsX=[(px,None)]+([(px+1,X[px])] if px<len(X) else [])
            optsY=[(py,None)]+([(py+1,Y[py])] if py<len(Y) else [])
            for nx,cx in optsX:
                for ny,cy in optsY:
                    # remaining rows must accommodate remaining letters
                    rem=R-r-1
                    if len(X)-nx>rem or len(Y)-ny>rem: continue
                    row=''
                    for c in order:
                        if c=='A': row+=A[r]
                        elif c=='Z': row+=Z[r]
                        elif c=='X': row+= cx or ''
                        else: row+= cy or ''
                    s2=sc+inc(txt,row)
                    key=(nx,ny)
                    # keep best per (nx,ny) — but text matters for future; approximate
                    if key not in new or new[key][0]<s2: new[key]=(s2,txt+row)
        states=new
    fin=[v for k,v in states.items() if k==(len(X),len(Y))]
    return max(fin) if fin else None
orders=['ZAXY','ZAYX','XZAY','YZAX','XYZA','YXZA']
res=[]
for b in range(44,49):
    X=t[24:b];Y=t[b:68]
    if len(X)>24 or len(Y)>24: continue
    for o in orders:
        r=solve(o,X,Y)
        if r: res.append((r[0]/ (len(r[1])-3),b,o,r[1]))
res.sort(reverse=True)
for r in res[:10]: print(round(r[0],3),r[1],r[2],r[3])
