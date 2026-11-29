import itertools, json, numpy as np, sys
from canon import load
gl=load('fit_out4.json')
cr = [(0,'T','H'),(1,'E','R'),(2,'E','_'),(3,'A','R')]
F = ['UL','UR','cu','LL','LR','cl']
RAD=[4,4,2,4,4,2]
cs=np.array([[gl[gi][1][f] for f in F] for gi,_,_ in cr])   # 4x6
perms4=list(itertools.permutations(range(4)))
armd=np.array([[p[s] for s in range(4)] for p in perms4])         # 24x4 : digit for state
def crib_digits(fi):
    if RAD[fi]==4:
        return armd[:,cs[:,fi]]            # 24 x 4
    else:
        return np.array([[0,1],[1,0]])[:, cs[:,fi]]   # 2 x 4
CD=[crib_digits(fi) for fi in range(6)]
# targets
targets=set()
letter_c=[(c1,c2) for _,c1,c2 in cr]
for swap in (0,1):
  for b in range(20,41):
    for o in range(0,2):
      for s in range(0,33):
        def v(ch): return s if ch=='_' else ord(ch)-65+o
        t=[]
        for c1,c2 in letter_c:
            a,bb=(v(c1),v(c2)) if not swap else (v(c2),v(c1))
            t.append(b*a+bb)
        if max(t)<1024 and min(t)>=0:
            targets.add((tuple(t),swap,b,o,s))
tcode={}
for t,swap,b,o,s in targets:
    code=t[0]+1024*t[1]+1024**2*t[2]+1024**3*t[3]
    tcode.setdefault(code,[]).append((swap,b,o,s))
tarr=np.array(sorted(tcode))
print(len(tarr),'target codes')
hits=[]
for order in itertools.permutations(range(6)):
    place=[0]*6; mult=1
    for f in reversed(order):
        place[f]=mult; mult*=RAD[f]
    # build P (4 cribs) over grid
    shape=[CD[f].shape[0] for f in range(6)]
    P=np.zeros(shape+[4],dtype=np.int64)
    for f in range(6):
        sh=[1]*6+[4]; sh[f]=shape[f]
        P=P+(place[f]*CD[f]).T.reshape([shape[f]]+[1]*0+[4]).reshape(sh) if False else P
    # simpler explicit broadcasting
    P=0
    for f in range(6):
        arr=(place[f]*CD[f])           # shape[f] x 4
        sh=[1]*7; sh[f]=shape[f]; sh[6]=4
        P=P+arr.reshape(sh)
    code=P[...,0]+1024*P[...,1]+1024**2*P[...,2]+1024**3*P[...,3]
    m=np.isin(code,tarr)
    if m.any():
        idx=np.argwhere(m)
        for ix in idx[:5]:
            c=int(code[tuple(ix)])
            hits.append((order,tuple(int(i) for i in ix),tcode[c]))
print(len(hits))
for h in hits[:30]: print(h)
json.dump([[list(h[0]),list(h[1]),h[2]] for h in hits],open('brute3.json','w'))
