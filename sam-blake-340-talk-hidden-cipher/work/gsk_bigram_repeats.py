# Substitution-invariant transposition test (Z340 style): repeated bigrams at 1D periods and 2D offsets.
import numpy as np, random
from collections import Counter
ct=open('ct.txt').read().strip(); N=len(ct)
a=(np.frombuffer(ct.encode(),dtype=np.uint8)-97).astype(np.int64)
def rep1d(x,p,cyc):
    if cyc: b=x*26+np.roll(x,-p)
    else: b=x[:-p]*26+x[p:]
    c=np.bincount(b,minlength=676); return int((c*(c-1)//2).sum())   # pairs of equal bigrams
def rep2d(x,H,W,dr,dc):
    g=x.reshape(H,W); h=np.roll(np.roll(g,-dr,0),-dc,1)
    b=(g*26+h).ravel(); c=np.bincount(b,minlength=676); return int((c*(c-1)//2).sum())
def profile(x):
    out={}
    for p in range(1,N): out[('1Dcyc',p)]=rep1d(x,p,True)
    for p in range(1,N//2): out[('1Dlin',p)]=rep1d(x,p,False)
    for H,W in [(11,26),(26,11),(13,22),(22,13),(2,143)]:
        for dr in range(H):
            for dc in range(W):
                if dr or dc: out[(f'2D{H}x{W}',dr,dc)]=rep2d(x,H,W,dr,dc)
    return out
real=profile(a)
random.seed(3); nulls=[]
for k in range(200):
    l=a.copy(); np.random.default_rng(k).shuffle(l); nulls.append(profile(l))
keys=list(real)
M=np.array([[n[k] for k in keys] for n in nulls]); mu=M.mean(0); sd=M.std(0)+1e-9
z=(np.array([real[k] for k in keys])-mu)/sd
order=np.argsort(-z)
print('top real z-scores (substitution-invariant repeated-bigram pairs):')
for i in order[:12]: print(f'  {str(keys[i]):28s} pairs {real[keys[i]]:4d}  null mean {mu[i]:.1f} sd {sd[i]:.1f}  z {z[i]:+.2f}')
# family-wise: distribution of max z among nulls
Zn=(M-mu)/sd
print('real max z %.2f; null max z: median %.2f, 95th pct %.2f, max %.2f'%(z.max(),np.median(Zn.max(1)),np.percentile(Zn.max(1),95),Zn.max(1).max()))
# positive control: English 286 letters under random mono-sub, then 1D decimation 19 / 2D decimation
txt=open('/private/tmp/claude-501/s/845569979731/scratchpad/col/in/pt_zod.txt').read().strip().lower()[:286]
pt=(np.frombuffer(txt.encode(),dtype=np.uint8)-97).astype(np.int64)
sub=np.random.default_rng(9).permutation(26); s=sub[pt]
for nm,perm in [('1D step 19',np.array([(19*i)%N for i in range(N)])),('2D 11x26 step(3,7)',np.array([((3*i)%11)*26+(7*i)%26 for i in range(N)]))]:
    c=np.empty(N,int); c[perm]=s   # plaintext i goes to CT position perm[i]
    pr=profile(c); kk=max(pr,key=lambda k:(pr[k]-mu[keys.index(k)])/sd[keys.index(k)])
    print('control',nm,'-> best',kk,'z %+.2f'%((pr[kk]-mu[keys.index(kk)])/sd[keys.index(kk)]))
