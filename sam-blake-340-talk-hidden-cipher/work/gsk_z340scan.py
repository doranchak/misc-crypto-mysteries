"""Z340-style scan: homophonic/mono substitution + sectioned constant-step transposition on an H x W grid.
For each row-section [r0,r1) and each step (1D cyclic step s, or 2D torus step (dr,dc) read/write),
un-transpose that section only (other rows left as given) and solve the whole text with azsolve
(any many-to-one substitution).  A right section shows up as a score jump over the other candidates.
usage: z340scan.py CIPHER.num OUT.tsv [H W] [workers]"""
import sys, subprocess, os, numpy as np
from math import gcd
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__))
cip=list(map(int,open(sys.argv[1]).read().split())); N=len(cip)
H,W=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (11,26)
H=min(H,N//W)
NW=int(sys.argv[5]) if len(sys.argv)>5 else 4
def phi_ok(a,m): return gcd(a,m)==1
cands=[]
MINH=int(os.environ.get('MINH','2'))
for r0 in range(H):
    for r1 in range(r0+MINH,H+1):
        h=r1-r0; M=h*W; base=r0*W
        for s in range(1,M):
            if phi_ok(s,M): cands.append((r0,r1,'1D',s,0,'read',[base+(k*s)%M for k in range(M)]))
        if gcd(h,W)==1:
            for dr in range(1,h) if h>1 else [0]:
                if not phi_ok(dr,h): continue
                for dc in range(1,W):
                    if not phi_ok(dc,W): continue
                    order=[base+((k*dr)%h)*W+(k*dc)%W for k in range(M)]
                    cands.append((r0,r1,'2D',dr,dc,'read',order))
                    inv=[0]*M
                    for k,o in enumerate(order): inv[o-base]=base+k
                    cands.append((r0,r1,'2D',dr,dc,'write',inv))
print(len(cands),'candidates',flush=True)
def run(c):
    r0,r1,typ,a,b,d,order=c
    seq=cip[:r0*W]+[cip[o] for o in order]+cip[r1*W:]
    fn=f'/tmp/z340_{os.getpid()}_{r0}_{r1}_{typ}_{a}_{b}_{d}.num'
    open(fn,'w').write(' '.join(map(str,seq)))
    out=subprocess.run([D+'/azsolve',fn,D+'/ng5.bin','-n','5','-A','26','-factor','55.92','-ew','0.75','-temp','700',
                        '-iters',os.environ.get('ITERS','200000'),'-r',os.environ.get('RESTARTS','2'),'-t','1','-q','-seed','3'],capture_output=True,text=True).stdout
    os.remove(fn)
    sc=max(float(l.split('score')[1].split()[0]) for l in out.splitlines() if l.startswith('RANK'))
    return (sc,r0,r1,typ,a,b,d)
res=[]
with ThreadPoolExecutor(NW) as ex:
    for i,r in enumerate(ex.map(run,cands)):
        res.append(r)
        if i%500==0: print(i,flush=True)
res.sort(reverse=True)
with open(sys.argv[2],'w') as f:
    for r in res: f.write('\t'.join(map(str,r))+'\n')
sc=np.array([r[0] for r in res]); print('median %.1f  p99 %.1f  max %.1f'%(np.median(sc),np.percentile(sc,99),sc.max()))
for r in res[:8]: print(r)
