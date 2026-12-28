import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import _q,FLOOR
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t)
def sc(s): return sum(_q.get(s[i:i+4],FLOOR) for i in range(len(s)-3))/(len(s)-3)
A1,A2,Z1,Z2=t[0:12],t[12:24],t[68:80],t[80:92]
res=[]
for c1 in range(33,38):
  for c2 in range(44,49):
    for c3 in range(55,60):
      S=[t[24:c1],t[c1:c2],t[c2:c3],t[c3:68]]
      units=[('P1',[Z1,A1]),('P2',[Z2,A2])]+[(f'S{i}',[S[i]]) for i in range(4)]
      for perm in itertools.permutations(range(6)):
        cols=[]
        for u in perm: cols+=units[u][1]
        m=max(len(c) for c in cols)
        for al in (0,1):
          if al==0: p=''.join(c[r] for r in range(m) for c in cols if r<len(c))
          else: p=''.join(c[r-(m-len(c))] for r in range(m) for c in cols if r-(m-len(c))>=0)
          res.append((sc(p),(c1,c2,c3),tuple(units[u][0] for u in perm),al,p))
      res.sort(reverse=True);res=res[:200]
for r in res[:10]: print(round(r[0],3),r[1],r[2],r[3],r[4])
