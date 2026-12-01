import json, numpy as np
from PIL import Image
im=np.array(Image.open('cipher.png').convert('L')).astype(float)/255
d=json.load(open('work/comps.json'))
C={"'":1,',':1,'.':1,'?':2,'A':1,'I':5,'a':1,'b':5,'c':2,'d':2,'e':5,'f':1,'g':2,'h':3,'i':5,'k':2,'l':1,'m':1,'n':1,'o':2,'p':2,'r':1,'s':3,'t':3,'u':2,'v':1,'w':1,'y':2,'z':2}
glyphs=[]
for li,L in enumerate(d):
    for wi,(w,cs) in enumerate(zip(L['plain'],L['words'])):
        k=0
        for ci,ch in enumerate(w):
            g=cs[k:k+C[ch]];k+=C[ch]
            x0=min(c[0] for c in g);y0=min(c[1] for c in g);x1=max(c[2] for c in g);y1=max(c[3] for c in g)
            glyphs.append(dict(line=li+1,word=wi,idx=ci,ch=ch,box=[x0,y0,x1,y1],ncomp=len(g)))
        assert k==len(cs)
# check overlap between consecutive glyphs
for a,b in zip(glyphs,glyphs[1:]):
    if a['line']==b['line'] and b['box'][0]<a['box'][2]:
        print('overlap',a['ch'],b['ch'],a['line'],a['box'],b['box'])
# consistency: per letter, compare size and pixel similarity to first instance
from collections import defaultdict
by=defaultdict(list)
for g in glyphs: by[g['ch']].append(g)
def crop(g,pad=4):
    x0,y0,x1,y1=g['box'];return im[y0-pad:y1+pad,x0-pad:x1+pad]
worst=[]
for ch,gs in sorted(by.items()):
    sizes=[(g['box'][2]-g['box'][0],g['box'][3]-g['box'][1]) for g in gs]
    ref=1-crop(gs[0])
    scores=[]
    for g in gs[1:]:
        c=1-crop(g)
        if c.shape!=ref.shape:
            h=min(c.shape[0],ref.shape[0]);w=min(c.shape[1],ref.shape[1]);c2=c[:h,:w];r2=ref[:h,:w]
        else: c2,r2=c,ref
        s=(c2*r2).sum()/np.sqrt((c2*c2).sum()*(r2*r2).sum())
        scores.append(round(s,3))
    ys=[g['box'][1] for g in gs]; ybase=[g['box'][3]-[130,317,497,678,853,1039,1220,1411,1583,1763][g['line']-1] for g in gs]
    print(ch,len(gs),'sizes',sorted(set(sizes)),'corr min',min(scores) if scores else '-','ybase',sorted(set(ybase)))
json.dump(glyphs,open('work/glyphs.json','w'),indent=0)
