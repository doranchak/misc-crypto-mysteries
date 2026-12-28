import sys
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import _q,FLOOR
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3
cols=[t[28:40],t[80:92],t[12:24],t[68:80],t[0:12],t[40:52],t[52:64]]
rows=[''.join(c[r] for c in cols) for r in range(12)]
for i,r in enumerate(rows): print(i,r)
def q(s): return sum(_q.get(s[i:i+4],FLOOR) for i in range(len(s)-3))
N=12
w=[[q(rows[i][-3:]+rows[j][:3]) if i!=j else -1e9 for j in range(N)] for i in range(N)]
# Held-Karp for best path (any start/end)
import itertools
INF=-1e18
dp={}
for i in range(N): dp[(1<<i,i)]=(0,None)
for mask in range(1,1<<N):
    for last in range(N):
        if (mask,last) not in dp: continue
        v=dp[(mask,last)][0]
        for nx in range(N):
            if mask>>nx&1: continue
            k=(mask|1<<nx,nx);nv=v+w[last][nx]
            if k not in dp or dp[k][0]<nv: dp[k]=(nv,last)
full=(1<<N)-1
ends=sorted(((dp[(full,l)][0],l) for l in range(N)),reverse=True)
for sc,l in ends[:3]:
    path=[];mask=full;cur=l
    while cur is not None:
        path.append(cur);prev=dp[(mask,cur)][1];mask^=1<<cur;cur=prev
    path=path[::-1]
    print(round(sc,1),path,' '.join(rows[i] for i in path))
