import json, numpy as np
from PIL import Image
import os
SP=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
boxes=json.load(open(SP+'results/boxes_auto.json'))
im=np.array(Image.open(SP+'images/original.png').convert('RGB')).astype(int)
R,G,B=im[...,0],im[...,1],im[...,2]
ink=((R<70)&(G<110)&(B>100))|(R+G+B<250); ink[:,:46]=False
def split(g,k):
    x0,y0,x1,y1=g[:4]
    col=ink[y0:y1,x0:x1].sum(0)
    # find zero runs
    runs=[];i=0
    while i<len(col):
        if col[i]==0:
            j=i
            while j<len(col) and col[j]==0: j+=1
            runs.append((j-i,(i+j)//2)); i=j
        else: i+=1
    cuts=sorted([c for _,c in sorted(runs,reverse=True)[:k-1]])
    if len(cuts)<k-1:
        # fallback: min-ink columns near equal partitions
        cuts=[]
        for m in range(1,k):
            t=int(len(col)*m/k); w=max(3,len(col)//(3*k))
            seg=col[max(0,t-w):t+w]; cuts.append(max(0,t-w)+int(np.argmin(seg)))
    edges=[0]+cuts+[x1-x0]; out=[]
    for a,b in zip(edges[:-1],edges[1:]):
        sub=ink[y0:y1,x0+a:x0+b]; ys=np.where(sub.any(1))[0]; xs=np.where(sub.any(0))[0]
        if len(xs)==0: out.append([x0+a,y0,x0+b,y1]); continue
        out.append([int(x0+a+xs[0]),int(y0+ys[0]),int(x0+a+xs[-1]+1),int(y0+ys[-1]+1)])
    return out
from scipy import ndimage as ndi
def tighten(b):
    # drop stray specks: keep components >= 5% of the largest one inside the box
    x0,y0,x1,y1=b; sub=ink[y0:y1,x0:x1]
    lab,n=ndi.label(sub,structure=np.ones((3,3)))
    if n<=1: return [int(v) for v in b]
    sz=ndi.sum(sub,lab,range(1,n+1)); keep=np.isin(lab,1+np.where(sz>=max(4,0.05*sz.max()))[0])
    ys=np.where(keep.any(1))[0]; xs=np.where(keep.any(0))[0]
    return [int(x0+xs[0]),int(y0+ys[0]),int(x0+xs[-1]+1),int(y0+ys[-1]+1)]
lines=[];result={}
for L in open(SP+'work/transcription.txt'):
    L=L.strip()
    if not L or L.startswith('#'): continue
    name,toks=L.split(':',1); toks=toks.split()
    bl=boxes[name]; i=0; glyphs=[]
    for t in toks:
        if t=='-': i+=1; continue
        if '*' in t:
            lab,k=t.split('*'); k=int(k); gs=bl[i:i+k]; i+=k
            glyphs.append((lab,[min(g[0] for g in gs),min(g[1] for g in gs),max(g[2] for g in gs),max(g[3] for g in gs)]))
        elif '+' in t:
            labs=t.split('+'); parts=split(bl[i],len(labs)); i+=1
            for lab,p in zip(labs,parts): glyphs.append((lab,p))
        else:
            glyphs.append((t,bl[i][:4])); i+=1
    if i!=len(bl): print('BOX MISMATCH',name,i,len(bl))
    glyphs=[(lab,tighten(b)) for lab,b in glyphs]
    result[name]=glyphs
json.dump(result,open(SP+'results/glyphs.json','w'))
allt=[g[0] for v in result.values() for g in v]
from collections import Counter
c=Counter(allt)
print('tokens',len(allt),'types',len(c))
print('blue',sum(len(v) for k,v in result.items() if k[0]=='B'),'black',sum(len(v) for k,v in result.items() if k[0]=='K'))
print(c.most_common())
