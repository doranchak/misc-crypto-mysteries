import json
C=json.load(open('consts.json'))
G=[l.split() for l in open('grid.txt')]
R,W=14,13
lines=[]
dirs=[(0,1),(1,0),(1,1),(1,-1),(0,-1),(-1,0),(-1,-1),(-1,1)]
for i in range(R):
  for j in range(W):
    for di,dj in dirs:
      s='';y,x=i,j
      while 0<=y<R and 0<=x<W:
        s+=G[y][x]; y+=di;x+=dj
      lines.append(((i+1,j+1),(di,dj),s))
res=[]
for k,cs in C.items():
  for pre_off in (0,1,2):
    pref=cs[pre_off:pre_off+30]
    for start,d,s in lines:
      L=0
      while L<len(s) and L<len(pref) and s[L]==pref[L]: L+=1
      if L>=4: res.append((L,k,pre_off,start,d,s[:L]))
res.sort(reverse=True)
for r in res[:25]: print(r)
