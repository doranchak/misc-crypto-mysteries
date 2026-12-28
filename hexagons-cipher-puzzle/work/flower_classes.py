# Flower tilings: class each complete flower by (centre, petal pattern) with/without rotation invariance
import json
from collections import Counter
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def add(a,b,k=1): return (a[0]+k*b[0],a[1]+k*b[1])
def iso(seq):
    m={};return tuple(m.setdefault(x,len(m)) for x in seq)
END=iso('ENDLESS')
for chir in (0,1):
    if chir==0: v1=add(add((0,0),D[0],2),D[1]); v2=add(add((0,0),D[1],2),D[2])
    else: v1=add(add((0,0),D[0],2),D[5]); v2=add(add((0,0),D[5],2),D[4])
    for off in [(0,0)]+D:
        centers=set()
        for a in range(-20,21):
            for b in range(-20,21):
                c=(off[0]+a*v1[0]+b*v2[0], off[1]+a*v1[1]+b*v2[1])
                if c in col: centers.add(c)
        comp=sorted(c for c in centers if all(add(c,d) in col for d in D))
        for mode in ('exact','necklace','count'):
            cls=[]
            for c in comp:
                bits=''.join('1' if col[add(c,d)]=='G' else '0' for d in D)
                if mode=='necklace': bits=min(bits[i:]+bits[:i] for i in range(6))
                if mode=='count': bits=str(bits.count('1'))
                cls.append(col[c]+bits)
            k=len(set(cls))
            st=iso(cls[:7])==END
            print(chir,off,mode,'n',len(comp),'distinct',k,'ENDLESS-start',st, Counter(cls).most_common(3))
