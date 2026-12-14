#!/opt/homebrew/bin/python3.11
"""Shift model c(sym) = p + k(i): same symbol at i,j => k(j)-k(i) = p_i - p_j. Union-find with offsets over positions."""
import sys; sys.path.insert(0,'.')
from tr import toks
from collections import defaultdict
PT="HEY EVERYONE | I TOOK SOME INSPIRATION FROM VINEGRE SQUARE WHEN MAKING THIS | HAPPY DECODING | THERE ARE ONE HUNDRED FOUR UNIQUE CHARACTERS"
plain=[ord(c)-65 for c in PT if c.isalpha()]
glyph=[t for t in toks if t not in ('|','||')]
rel=[];sent=[];r=0;si=0
for t in toks:
    if t=='||': r=0; si+=1; continue
    if t=='|': continue
    rel.append(r); sent.append(si); r+=1
n=len(glyph)
par=list(range(n)); off=[0]*n   # k(i) = k(root) + off[i]
def find(i):
    if par[i]==i: return i,0
    r,o=find(par[i]); par[i]=r; off[i]=off[i]+o; return r,off[i]
conf=[]
def union(i,j,d):  # k(j)-k(i)=d
    ri,oi=find(i); rj,oj=find(j)
    if ri==rj:
        if oj-oi!=d: conf.append((i,j,d,oj-oi))
        return
    par[rj]=ri; off[rj]=oi+d-oj
first={}
for i,(g,p) in enumerate(zip(glyph,plain)):
    if g in first: j=first[g]; union(j,i,plain[j]-p)
    else: first[g]=i
comps=defaultdict(list)
for i in range(n):
    r,o=find(i); comps[r].append((i,o))
print('conflicts',conf)
cid={}
for r,l in sorted(comps.items(),key=lambda x:-len(x[1])):
    cid[r]=chr(65+len(cid)) if len(cid)<26 else chr(97+len(cid)-26)
for s in range(4):
    line=[]
    for i in range(n):
        if sent[i]!=s: continue
        r,o=find(i); line.append(f"{rel[i]}:{cid[r]}{o:+d}")
    print('S%d'%(s+1),' '.join(line))
print({cid[r]:len(l) for r,l in comps.items()})
