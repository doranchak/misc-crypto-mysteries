import sys, math, random, collections
import numpy as np
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lines import SECTIONS
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
PEN=float(sys.argv[2]) if len(sys.argv)>2 else 6.0
TOPN=int(sys.argv[3]) if len(sys.argv)>3 else 40000
drop_struck=True
wl=[]
for ln in open('/Users/doranchak/projects/github/kryptos/ciphers/cipher-generator/english_words__practicalcryptography_percentile_99.txt'):
    w,c=ln.split()
    if w.isalpha(): wl.append((w,int(c)))
wl=wl[:TOPN]
tot=sum(c for w,c in wl)
bylen=collections.defaultdict(list)
for w,c in wl: bylen[len(w)].append((w,math.log(c/tot)))
WA={};WF={};WW={}
for L,ws in bylen.items():
    WA[L]=np.array([[ord(ch)-65 for ch in w] for w,f in ws],dtype=np.int8)
    WF[L]=np.array([f for w,f in ws]); WW[L]=[w for w,f in ws]
lines=[]
for s,ls in SECTIONS.items():
    for l in ls:
        l=[g for g in l if not (drop_struck and g=='ST')]
        lines.append((s,l))
glyphs=sorted({g for s,l in lines for g in l})
gi={g:i for i,g in enumerate(glyphs)}
LI=[np.array([gi[g] for g in l]) for s,l in lines]
def score(m, detail=False):
    tot=0; out=[]
    for (s,l),idx in zip(lines,LI):
        L=len(l)
        letters=m[idx]
        mism=(WA[L]!=letters[None,:]).sum(1)
        c=WF[L]-PEN*mism
        j=int(np.argmax(c)); tot+=c[j]
        if detail: out.append((s,' '.join(l),WW[L][j],int(mism[j])))
    # small penalty for homophones (many glyphs -> same letter)
    cnt=np.bincount(m,minlength=26)
    tot-=1.0*np.maximum(cnt-1,0).sum()
    return (tot,out) if detail else tot
m=np.array([random.randrange(26) for g in glyphs])
cur=score(m); best=(cur,m.copy())
T=5.0
for it in range(60000):
    T=5.0*(1-it/60000)+0.05
    m2=m.copy(); k=random.randrange(len(glyphs)); m2[k]=random.randrange(26)
    s2=score(m2)
    if s2>cur or random.random()<math.exp((s2-cur)/T):
        m,cur=m2,s2
        if cur>best[0]: best=(cur,m.copy())
sc,det=score(best[1],True)
print('score %.1f'%sc, ' '.join('%s=%s'%(g,chr(65+best[1][gi[g]])) for g in glyphs))
for d in det: print('  ',d)
