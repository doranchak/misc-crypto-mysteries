"""Keyless attack on Duman's 2012 challenge construction:
   cyclic alphabetical homophonic (H1) + periodic additive shift of symbol numbers mod M (H2).
   1) period from same-symbol coincidence z-scores at multiples of p
   2) per-column feasible shifts: H1 symbols occupy a contiguous range [0,W) -> each column's values
      must fit inside a window of width W after subtracting its shift
   3) among feasible keys, maximise the cyclic-homophone signature (perfect s/s+1 alternation)
usage: attack.py CIPHER.num [M=57] [--period P] [--out H1.num]"""
import sys, math, itertools, collections
sys.path.insert(0, __file__.rsplit('/',1)[0] if '/' in __file__ else '.')
from detect import cyc_score
args=sys.argv[1:]
fn=args[0]; M=57; P=None; out=None
if '--period' in args: P=int(args[args.index('--period')+1])
if '--out' in args: out=args[args.index('--out')+1]
c=[int(x) for x in open(fn).read().split()]; N=len(c)
tot=sum(1 for i in range(N) for j in range(i+1,N) if c[i]==c[j]); base=tot/(N*(N-1)/2)
def zper(p):
    s=n=0
    for i in range(N):
        for j in range(i+p,N,p): s+=c[i]==c[j]; n+=1
    e=n*base; return (s-e)/math.sqrt(e)
def width(vals):
    vals=sorted(set(vals))
    if len(vals)==1: return 1
    g=max(((vals[(j+1)%len(vals)]-vals[j])%M or M) for j in range(len(vals)))
    return M-g+1
if P is None:
    # period = smallest p whose columns each fit in a narrow window of symbol values
    # (random text: max column width ~ 54 of 57; the H1 range is only W wide)
    wid={p:max(width(c[a::p]) for a in range(p)) for p in range(1,21)}
    print('max column window width by period', ' '.join(f'{p}:{w}' for p,w in wid.items()))
    P=min(p for p in wid if wid[p]<=M-8)
    print('-> P =',P)
cls=[[c[i] for i in range(a,N,P)] for a in range(P)]
best=None
for W in range(20,M+1):
    feas=[[k for k in range(M) if all((v-k)%M<W for v in cl)] for cl in cls]
    if any(len(f)==0 for f in feas): continue
    ncomb=1
    for f in feas: ncomb*=len(f)
    if ncomb>200000: break
    res=[]
    for ks in itertools.product(*feas):
        h=[(v-ks[i%P])%M for i,v in enumerate(c)]
        res.append((cyc_score(h,M),ks))
    res.sort(reverse=True)
    print(f'W={W} feasible-shift counts {[len(f) for f in feas]} combos {ncomb} best {res[0][0]} key {res[0][1]} runner-up {res[1][0] if len(res)>1 else None}')
    if best is None or res[0][0]>best[0]: best=(res[0][0],res[0][1],W)
print('BEST', best)
ks=best[1]
h=[(v-ks[i%P])%M for i,v in enumerate(c)]
lo=min(h); h=[x-lo for x in h]
print('key (shifts, H1 origin 0):', tuple((k+lo)%M for k in ks))
if out: open(out,'w').write(' '.join(map(str,h)))
