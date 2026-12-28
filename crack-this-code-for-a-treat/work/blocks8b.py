import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import _q,FLOOR
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t)
def sc(s): return sum(_q.get(s[i:i+4],FLOOR) for i in range(len(s)-3))/(len(s)-3)
A1,A2,Z1,Z2=t[0:12],t[12:24],t[68:80],t[80:92]
BLK=[Z2,A2,Z1,A1]
res=[]
for c1 in range(33,38):
  for c2 in range(44,49):
    for c3 in range(55,60):
      S=[t[24:c1],t[c1:c2],t[c2:c3],t[c3:68]]
      for perm in itertools.permutations(range(5)):
        for rv in itertools.product((0,1),repeat=4):
          cols=[]
          for u in perm:
            if u==4: cols+=BLK
            else: cols.append(S[u][::-1] if rv[u] else S[u])
          for al in (0,1):
            if al==0: p=''.join(c[r] for r in range(12) for c in cols if r<len(c))
            else: p=''.join(c[r-(12-len(c))] for r in range(12) for c in cols if 0<=r-(12-len(c))<len(c))
            res.append((sc(p),(c1,c2,c3),perm,rv,al,p))
      res.sort(reverse=True);res=res[:300]
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/blocks8b.txt','w') as f:
  for r in res: f.write(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]} {r[4]} {r[5]}\n')
for r in res[:12]: print(round(r[0],3),r[1],r[2],r[3],r[4],r[5])
