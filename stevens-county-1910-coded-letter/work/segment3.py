import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
B={'p1':('14.tif',[212,290,339,412,496,566,642,713,792,875,956,1031,1107,1199,1261,1352,1418,1500,1568,1648,1716,1812,1896,1966]),
   'p2':('15.tif',[50,97,195,266,351,418,487,578,642,722,803,879,958,1027,1112,1188,1264,1349,1418,1492,1568])}
out=[]
for p,(f,b) in B.items():
    a=np.array(Image.open('source/'+f).convert('L')).astype(np.uint8)
    ink=a<105
    hl=ndi.binary_opening(ndi.binary_closing(ink,structure=np.ones((1,15))),structure=np.ones((1,60)))
    # keep only thin parts of lines: pixels whose vertical run is short
    vert=ndi.binary_opening(ink,structure=np.ones((5,1)))
    hl=hl & ~vert
    vl=ndi.binary_opening(ink,structure=np.ones((70,1)))
    clean=ink & ~ndi.binary_dilation(hl,structure=np.ones((3,1))) & ~vl
    Image.fromarray(np.where(clean,0,255).astype(np.uint8)).save(f'work/{p}_clean.png')
    lab,n=ndi.label(ndi.binary_dilation(clean,iterations=2))
    objs=ndi.find_objects(lab)
    comps=[]
    for i,sl in enumerate(objs):
        ys,xs=sl
        area=int((clean[sl]&(lab[sl]==i+1)).sum())
        if area<15: continue
        comps.append(dict(x0=xs.start,x1=xs.stop,y0=ys.start,y1=ys.stop,cy=(ys.start+ys.stop)/2,area=area))
    for li in range(len(b)-1):
        s,e=b[li],b[li+1]
        cs=sorted([c for c in comps if s<=c['cy']<e and c['x0']>95 and c['x1']<1690],key=lambda c:c['x0'])
        toks=[]
        for c in cs:
            if toks and c['x0']-toks[-1]['x1']<12:
                t=toks[-1]; t['x1']=max(t['x1'],c['x1']); t['y0']=min(t['y0'],c['y0']); t['y1']=max(t['y1'],c['y1']); t['n']+=1; t['area']+=c['area']
            else: toks.append(dict(x0=c['x0'],x1=c['x1'],y0=c['y0'],y1=c['y1'],n=1,area=c['area']))
        for k,t in enumerate(toks): t.update(page=p,line=li+1,idx=k+1); out.append(t)
        print(p,li+1,len(toks),' '.join(f"{t['x1']-t['x0']}" for t in toks))
json.dump(out,open('work/tokens_auto.json','w'))
print(len(out))
