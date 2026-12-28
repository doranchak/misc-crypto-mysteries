import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
import os
SP=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
im=np.array(Image.open(SP+'images/original.png').convert('RGB')).astype(int)
R,G,B=im[...,0],im[...,1],im[...,2]
rules=[56,99,144,194,245,293,342,391,440,489,537,584,633,682,729,776,822,868,920,967,1017,1063,1112,1158,1208,1254,1302,1352,1401,1446,1491]
ink_blue=(R<70)&(G<110)&(B>100)
ink_black=(R+G+B<250)
ink=ink_blue|ink_black
ink[:,:46]=False   # margin line
lab,n=ndi.label(ink,structure=np.ones((3,3)))
objs=ndi.find_objects(lab)
sizes=ndi.sum(ink,lab,range(1,n+1))
# text lines: blue lines between rules[2..14], black between rules[17..28]
lines=[]
for i in range(2,14): lines.append(('B%d'%(i-1),rules[i],rules[i+1]))
for i in range(17,28): lines.append(('K%d'%(i-16),rules[i],rules[i+1]))
comps={ln[0]:[] for ln in lines}
for k,sl in enumerate(objs):
    if sizes[k]<4: continue
    y0,y1=sl[0].start,sl[0].stop; x0,x1=sl[1].start,sl[1].stop
    cy=(y0+y1)/2
    # assign to line whose band contains center
    best=None
    for name,a,b in lines:
        if a-6<=cy<=b+6:
            d=abs(cy-(a+b)/2)
            if best is None or d<best[0]: best=(d,name)
    if best: comps[best[1]].append([x0,y0,x1,y1,int(sizes[k])])
# merge comps by x-overlap/gap into glyphs
gap=int(sys.argv[1]) if len(sys.argv)>1 else 3
out={}
for name,a,b in lines:
    cs=sorted(comps[name])
    glyphs=[]
    for c in cs:
        if glyphs and c[0]<=glyphs[-1][2]+gap:
            g=glyphs[-1]; g[0]=min(g[0],c[0]); g[1]=min(g[1],c[1]); g[2]=max(g[2],c[2]); g[3]=max(g[3],c[3]); g[4]+=c[4]
        else: glyphs.append(list(c))
    out[name]=glyphs
json.dump(out,open(SP+'results/boxes_auto.json','w'))
print({k:len(v) for k,v in out.items()}, sum(len(v) for v in out.values()))
