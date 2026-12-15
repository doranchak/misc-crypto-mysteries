import sys, itertools, collections
sys.path.insert(0,'.')
from detect import cyc_score
c=[int(x) for x in open('cipher.num').read().split()]
M=57; P=6; N=len(c)
W=int(sys.argv[1])
cls=[[c[i] for i in range(a,N,P)] for a in range(P)]
# feasible shifts per class: all values (v-k) mod M in [0,W-1]
feas=[]
for a in range(P):
    f=[k for k in range(M) if all((v-k)%M < W for v in cls[a])]
    feas.append(f)
print('feasible counts',[len(f) for f in feas], feas)
res=[]
for ks in itertools.product(*feas):
    h=[(v-ks[i%P])%M for i,v in enumerate(c)]
    cnt=collections.Counter(h)
    ic=sum(x*(x-1) for x in cnt.values())
    p,t=cyc_score(h,M)
    res.append((p,t,ic,ks))
res.sort(reverse=True)
for r in res[:15]: print(r)
print('by IC'); 
for r in sorted(res,key=lambda r:-r[2])[:10]: print(r)
