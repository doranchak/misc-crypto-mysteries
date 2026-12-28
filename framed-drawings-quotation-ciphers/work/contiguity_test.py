# usage: contiguity_test.py quotes.csv   (huggingface.co/datasets/jstet/quotes-500k)
import numpy as np, re, unicodedata, random
import sys
L="OFOCOHRUC WTLHSLIAL AROHLWSDE HTEESDSAS ETRHUAERP DNMDAIEGN SBBALECEP EEODHUADL HSSSEAFLE".split()
R="NIDDHITEB NNEAYHUOW BHPUOATTS EEVRIEALH ELNTIGHHW OLELOHGNT".split()
rng=np.random.default_rng(1); w=rng.integers(1,2**63,26,dtype=np.uint64)
def h(s): return w[[ord(c)-65 for c in s]].sum(dtype=np.uint64)
raw=unicodedata.normalize('NFKD',open(sys.argv[1],encoding='utf8',errors='ignore').read()).upper()
b=np.frombuffer(raw.encode('utf-32-le'),dtype=np.uint32); pos=np.flatnonzero((b>=65)&(b<=90)); x=(b[pos]-65).astype(np.int64)
c=np.concatenate([[np.uint64(0)],np.cumsum(w[x],dtype=np.uint64)])
v=np.sort(c[9:]-c[:-9])
def cnt(s): k=h(s); return int(np.searchsorted(v,k,'right')-np.searchsorted(v,k,'left'))
def stat(bl): return float(np.mean([np.log10(cnt(s)+.5) for s in bl]))
random.seed(5)
for nm,bl in (('LEFT',L),('RIGHT',R)):
    f=''.join(bl); sh=[]
    for _ in range(4000):
        t=random.sample(f,len(f)); sh.append(stat([''.join(t[i:i+9]) for i in range(0,len(t),9)]))
    en=[]
    for _ in range(2000):
        p=random.randrange(len(x)-100); t=''.join(chr(65+z) for z in x[p:p+len(f)]); en.append(stat([t[i:i+9] for i in range(0,len(t),9)])-0)
    o=stat(bl); print(nm,'observed %.2f | shuffled mean %.2f sd %.2f, share >= obs %.4f | real English mean %.2f sd %.2f, share <= obs %.3f'%(o,np.mean(sh),np.std(sh),np.mean(np.array(sh)>=o),np.mean(en),np.std(en),np.mean(np.array(en)<=o)))
c9=c[9:]-c[:-9]
for i in (1,7,8,2,12,15,9,10):
    s=(L+R)[i-1]; z=np.flatnonzero(c9==h(s)); from collections import Counter
    k=Counter(re.sub(r'[^A-Z]+',' ',raw[pos[p]:pos[p+8]+1]) for p in z)
    print(i,s,k.most_common(7))
