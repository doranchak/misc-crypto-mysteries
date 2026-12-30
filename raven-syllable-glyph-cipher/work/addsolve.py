import sys, math, random, numpy as np
sys.path.insert(0,'/private/tmp/claude-501/s/662165816230/scratchpad/work')
from lm import get_lm
from parse import load, parts
lm=get_lm()
rows=load()
words=[w for r in rows for w in r if w]
model=sys.argv[1] if len(sys.argv)>1 else 'M1'
seed=int(sys.argv[2]) if len(sys.argv)>2 else 0
def feats(g):
    TL,TR,BL,BR=parts(g)
    if model=='M1': return [('B',TL+BL),('T',TR),('R',BR)]
    if model=='M3': return [('L',TL),('l',BL),('T',TR),('R',BR)]
    if model=='M4': return [('B',TL+BL),('T',TR)]          # ignore BR
    if model=='M5': return [('B',TL+BL+BR),('T',TR)]
    if model=='M6': return [('B',TL+BL),('T',TR+BR)]
P={}
seq=[]
for w in words:
    for g in w:
        fs=[]
        for f in feats(g):
            if f not in P: P[f]=len(P)
            fs.append(P[f])
        seq.append(fs)
    seq.append(None)
seq=seq[:-1]
fixed={P[f] for f in P if f in [('T','A'),('R','a')]}
names=list(P)
nP=len(P)
idx=[i for i,s in enumerate(seq) if s is not None]
M=np.zeros((len(seq),nP))
for i,s in enumerate(seq):
    if s is not None:
        for j in s: M[i,j]+=1
sp=np.array([s is None for s in seq])
def dec(v):
    let=(M@v).astype(int)%26+1
    return np.where(sp,0,let)
def run(rnd,iters=60000):
    v=np.array([0 if j in fixed else rnd.randrange(26) for j in range(nP)])
    cur=lm.score(dec(v)); best=cur; bv=v.copy()
    free=[j for j in range(nP) if j not in fixed]
    T0,T1=15.0,0.3
    for it in range(iters):
        T=T0*(T1/T0)**(it/iters)
        j=rnd.choice(free); old=v[j]
        v[j]=(v[j]+rnd.randrange(1,26))%26
        new=lm.score(dec(v))
        if new>=cur or rnd.random()<math.exp((new-cur)/T): cur=new
        else: v[j]=old
        if cur>best: best=cur; bv=v.copy()
    return best,bv
rnd=random.Random(seed)
res=[]
for r in range(int(sys.argv[3]) if len(sys.argv)>3 else 6):
    b,v=run(rnd)
    s=''.join(' ' if x==0 else chr(96+x) for x in dec(v))
    res.append((b,s))
    print(round(b/len(s),3),s,flush=True)
