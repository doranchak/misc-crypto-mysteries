import json
C=json.load(open('consts.json'))
G=[l.split() for l in open('grid.txt')]
R,W=14,13
lines=[]
for i in range(R):
  for j in range(W):
    for di,dj in [(0,1),(1,0),(1,1),(1,-1),(0,-1),(-1,0),(-1,-1),(-1,1)]:
      s='';y,x=i,j
      while 0<=y<R and 0<=x<W:
        s+=G[y][x]; y+=di;x+=dj
      if len(s)>=8: lines.append(((i+1,j+1),(di,dj),s))
res=[]
for k,cs in C.items():
  for off in range(0,100):
    for st,d,s in lines:
      for L in (8,10,13):
        if len(s)<L: continue
        m=sum(a==b for a,b in zip(s[:L],cs[off:off+L]))
        if m>=L*0.75: res.append((m/L,m,L,k,off,st,d,s[:L],cs[off:off+L]))
res.sort(reverse=True)
seen=set()
for r in res:
    key=(r[5],r[6])
    if key in seen: continue
    seen.add(key); print(r)
    if len(seen)>15: break
