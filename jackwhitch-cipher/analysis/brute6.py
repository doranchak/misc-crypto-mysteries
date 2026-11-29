import itertools, json, numpy as np
from canon import load
gl=load('fit_out4.json')
cr=[(0,'T','H'),(1,'E','R'),(2,'E','_'),(3,'A','R')]
F=['UL','UR','cu','LL','LR','cl']; RAD=[4,4,2,4,4,2]
cs=np.array([[gl[gi][1][f] for f in F] for gi,_,_ in cr])
perms4=list(itertools.permutations(range(4)))
armd=np.array([[p[s] for s in range(4)] for p in perms4])
CD=[]
for fi in range(6):
    if RAD[fi]==4: CD.append(armd[:,cs[:,fi]])
    else: CD.append(np.array([[0,1],[1,0]])[:,cs[:,fi]])
shape=[c.shape[0] for c in CD]
# targets (difference tuples)
tdiff={}
for swap in (0,1):
  for o in (0,1):
    for s in (0,26,27,28,29,30,31,32):
      for b in range(20,41):
        def v(ch): return s if ch=='_' else ord(ch)-65+o
        t=[]
        for _,c1,c2 in cr:
            a,bb=(v(c1),v(c2)) if not swap else (v(c2),v(c1))
            t.append(b*a+bb)
        d=tuple(t[i]-t[0] for i in range(1,4))
        tdiff.setdefault(d,[]).append((swap,o,s,b))
codes={ (d[0]+2000)+4000*(d[1]+2000)+16000000*(d[2]+2000):d for d in tdiff}
carr=np.array(sorted(codes))
hits=[]
for order in itertools.permutations(range(6)):
    place=[0]*6; mult=1
    for f in reversed(order):
        place[f]=mult; mult*=RAD[f]
    P=0
    for f in range(6):
        arr=place[f]*CD[f]
        sh=[1]*7; sh[f]=shape[f]; sh[6]=4
        P=P+arr.reshape(sh)
    d1=P[...,1]-P[...,0]; d2=P[...,2]-P[...,0]; d3=P[...,3]-P[...,0]
    code=(d1+2000)+4000*(d2+2000)+16000000*(d3+2000)
    m=np.isin(code,carr)
    if m.any():
        for ix in np.argwhere(m)[:3]:
            c=int(code[tuple(ix)]); hits.append((order,tuple(int(i) for i in ix),tdiff[codes[c]]))
print(len(hits))
for h in hits[:30]: print(h)
