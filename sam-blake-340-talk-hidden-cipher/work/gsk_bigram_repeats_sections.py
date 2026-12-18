import numpy as np
ct=open('ct.txt').read().strip(); N=len(ct)
a=(np.frombuffer(ct.encode(),dtype=np.uint8)-97).astype(np.int64)
W=26; H=11
def stat(x):
    """for each row-section [r0,r1) of the 11x26 grid (>=3 rows): best excess of repeated-bigram pairs
       over 1D cyclic periods and 2D torus offsets within that section, normalised by section expectation"""
    res=[]
    for r0 in range(H):
        for r1 in range(r0+3,H+1):
            seg=x[r0*W:r1*W]; M=len(seg)
            f=np.bincount(seg,minlength=26); ioc=(f*(f-1)).sum()/(M*(M-1))
            exp=M*(M-1)/2*ioc*ioc   # expected equal-bigram pairs under random order (approx)
            best=0
            for p in range(1,M):
                b=seg*26+np.roll(seg,-p); c=np.bincount(b,minlength=676); v=(c*(c-1)//2).sum()
                best=max(best,(v-exp)/np.sqrt(exp+1))
            g=seg.reshape(r1-r0,W)
            for dr in range(r1-r0):
                for dc in range(W):
                    if dr or dc:
                        h=np.roll(np.roll(g,-dr,0),-dc,1); b=(g*26+h).ravel(); c=np.bincount(b,minlength=676); v=(c*(c-1)//2).sum()
                        best=max(best,(v-exp)/np.sqrt(exp+1))
            res.append(best)
    return np.array(res)
real=stat(a)
nulls=np.array([stat(np.random.default_rng(k).permutation(a)) for k in range(60)])
# per-section z against nulls, then family max
mu=nulls.mean(0); sd=nulls.std(0)+1e-9
zr=(real-mu)/sd; zn=(nulls-mu)/sd
print('real max section z %.2f ; nulls max: median %.2f 95pct %.2f'%(zr.max(),np.median(zn.max(1)),np.percentile(zn.max(1),95)))
secs=[(r0,r1) for r0 in range(H) for r1 in range(r0+3,H+1)]
for i in np.argsort(-zr)[:5]: print('  rows',secs[i],'z %.2f'%zr[i])
# control: Z340-like: substituted English; rows 0-4 2D step(1,2) torus, rows 5-9 1D step 29 cyclic, row 10 straight
txt=open('/private/tmp/claude-501/s/845569979731/scratchpad/col/in/pt_zod.txt').read().strip().lower()[:286]
pt=(np.frombuffer(txt.encode(),dtype=np.uint8)-97).astype(np.int64); s=np.random.default_rng(5).permutation(26)[pt]
c=np.empty(N,np.int64)
i=0
for k in range(130): r,cc=(k*1)%5,(k*3)%26; c[r*26+cc]=s[i]; i+=1     # rows 0-4: 2D torus step (1,3)
for k in range(130): c[130+(k*29)%130]=s[i]; i+=1                      # rows 5-9: 1D step 29 within section
for k in range(26): c[260+k]=s[i]; i+=1                                # row 10 straight
cs=stat(c); zc=(cs-mu)/sd
print('Z340-like control max section z %.2f at rows %s'%(zc.max(),secs[int(np.argmax(zc))]))
