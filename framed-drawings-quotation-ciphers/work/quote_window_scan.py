import numpy as np, re, sys, unicodedata, time
L="OFOCOHRUC WTLHSLIAL AROHLWSDE HTEESDSAS ETRHUAERP DNMDAIEGN SBBALECEP EEODHUADL HSSSEAFLE".split()
R="NIDDHITEB NNEAYHUOW BHPUOATTS EEVRIEALH ELNTIGHHW OLELOHGNT".split()
rng=np.random.default_rng(1); w=rng.integers(1,2**63,26,dtype=np.uint64)
def h(s): 
    with np.errstate(over='ignore'): return w[[ord(c)-65 for c in s]].sum(dtype=np.uint64)
t0=time.time()
raw=open(sys.argv[1],encoding='utf8',errors='ignore').read()
raw=unicodedata.normalize('NFKD',raw).upper()
b=np.frombuffer(raw.encode('utf-32-le'),dtype=np.uint32)
pos=np.flatnonzero((b>=65)&(b<=90)); x=(b[pos]-65).astype(np.int64)
c=np.concatenate([[np.uint64(0)],np.cumsum(w[x],dtype=np.uint64)])
print(sys.argv[1],len(x),'letters')
def show(p,n,tag):
    a=max(0,pos[p]-15); e=pos[min(p+n,len(pos)-1)]+15
    print(tag,'@',p,re.sub(r'\s+',' ',raw[a:e])[:300])
def win(target,n):
    return np.flatnonzero(c[n:]-c[:-n]==target)
for tag,s in (('LEFT',''.join(L)),('RIGHT',''.join(R)),('BOTH',''.join(L+R))):
    z=win(h(s),len(s)); print(tag,len(s),'whole-stone matches',len(z))
    for p in z[:5]: show(p,len(s),tag)
B=L+R; M=[]
for s in B:
    m=np.zeros(len(x)+20,bool); z=win(h(s),9); m[z]=1; M.append(m)
print('single-block hits',[int(m.sum()) for m in M])
# any ordered pair of blocks standing next to each other, plus exact 81/54 chains
seen={}
for i in range(15):
    zi=np.flatnonzero(M[i])
    for j in range(15):
        if i==j: continue
        for p in zi[M[j][np.minimum(zi+9,len(x))]]: seen.setdefault(int(p),(i+1,j+1))
print('adjacent-block pairs',len(seen))
for p,(i,j) in list(seen.items())[:12]: show(p,18,'blocks %d,%d'%(i,j))
print('%.0fs'%(time.time()-t0))
