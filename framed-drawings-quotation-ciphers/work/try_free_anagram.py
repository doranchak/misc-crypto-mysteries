import numpy as np, itertools, sys, math, time
import os; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','')
q=np.load(R+'decote-it-please-initials/work/quad_en.npy').reshape(26,26,26,26).astype(np.float32)
W={}
for l in open(R+'decote-it-please-initials/work/count_1w_top50k.txt'):
    w,c=l.split()[:2]; W[w.upper()]=int(c)
N=sum(W.values()); one={'A','I','O'}
LW={w:math.log10(c/N) for w,c in W.items() if len(w)>1 or w in one}
def seg(s):
    # best word segmentation; edges may be partial words (cheap penalty)
    n=len(s); b=[(0,[])]+[(-1e9,None)]*n
    for i in range(1,n+1):
        for j in range(max(0,i-14),i):
            w=s[j:i]; p=LW.get(w,-9-1.5*len(w))
            if b[j][0]+p>b[i][0]: b[i]=(b[j][0]+p,b[j][1]+[w])
    return b[n]
L="OFOCOHRUC WTLHSLIAL AROHLWSDE HTEESDSAS ETRHUAERP DNMDAIEGN SBBALECEP EEODHUADL HSSSEAFLE".split()
Rr="NIDDHITEB NNEAYHUOW BHPUOATTS EEVRIEALH ELNTIGHHW OLELOHGNT".split()
P=np.array(list(itertools.permutations(range(9))))
def adj(p): return all(max(abs(a//3-b//3),abs(a%3-b%3))==1 for a,b in zip(p,p[1:]))
K=np.array([p for p in itertools.permutations(range(9)) if adj(p)])
def run(bl,name,PS,B=6000):
    beam=[(0.0,'')]
    for bi,b in enumerate(bl):
        x=np.array([ord(c)-65 for c in b]); T=np.unique(x[PS],axis=0)
        s=sum(q[T[:,i],T[:,i+1],T[:,i+2],T[:,i+3]] for i in range(6))
        if not beam[0][1]:
            o=np.argsort(-s)[:B]; beam=[(float(s[k]),''.join(chr(65+c) for c in T[k])) for k in o]; continue
        tails={}
        for sc,t in beam: tails.setdefault(t[-3:],[]).append((sc,t))
        cand=[]
        best=np.argsort(-s)[:20000]; T=T[best]; s=s[best]
        for tl,ls in tails.items():
            a,c,d=[ord(z)-65 for z in tl]
            e=s+q[a,c,d,T[:,0]]+q[c,d,T[:,0],T[:,1]]+q[d,T[:,0],T[:,1],T[:,2]]
            k=min(60,len(e)-1); ix=np.argpartition(-e,k)[:k]
            for sc,t in sorted(ls,reverse=True)[:12]:
                for m in ix: cand.append((sc+float(e[m]),t,int(m)))
        cand.sort(key=lambda z:-z[0])
        beam=[(sc,t+''.join(chr(65+c) for c in T[m])) for sc,t,m in cand[:B]]
    n=len(beam[0][1])
    res=sorted(((seg(t),sc,t) for sc,t in beam),key=lambda z:-z[0][0])[:3]
    out=[name+' perms=%d'%len(PS)]
    for (ws,wd),sc,t in res: out.append('  word %.1f quad %.3f  %s'%(ws,sc/(n-3),' '.join(wd)))
    print('\n'.join(out),flush=True)
which,mode=sys.argv[1:3]
t0=time.time(); run({'L':L,'R':Rr}[which],which+' '+mode,{'any':P,'king':K}[mode]); print('  %.0fs'%(time.time()-t0))
