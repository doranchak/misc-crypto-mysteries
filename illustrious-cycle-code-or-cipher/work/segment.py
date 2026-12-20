"""Connected components on the normalised photo -> per-column glyph boxes (original orientation).
Merges nearby components vertically within a column (multi-stroke glyphs like * = H #)."""
from PIL import Image
import numpy as np, json
from scipy import ndimage
n=np.asarray(Image.open('img/original_norm.png')).astype(float)
H,W=n.shape
ink=n<150
ink=ndimage.binary_opening(ink,np.ones((2,1)))|ndimage.binary_opening(ink,np.ones((1,2)))
lab,k=ndimage.label(ink,np.ones((3,3)))
objs=ndimage.find_objects(lab)
comps=[]
for i,sl in enumerate(objs):
    ys,xs=sl; area=(lab[sl]==i+1).sum()
    if area<4: continue
    comps.append(dict(y0=ys.start,y1=ys.stop,x0=xs.start,x1=xs.stop,area=int(area)))
ys=[120,320,520,720,920,1120,1200,1253,1306]
A={1:[267,263,263,263,270,280,285,290,292],2:[218,218,220,223,230,243,247,250,252],3:[170,170,173,180,187,193,198,203,205],
   4:[115,120,122,130,140,147,155,163,166],5:[73,78,80,88,95,100,115,127,130],6:[40,42,47,55,62,72,80,90,93]}
def col_of(c):
    cy=(c['y0']+c['y1'])/2; cx=(c['x0']+c['x1'])/2
    d={k:abs(np.interp(cy,ys,v)-cx) for k,v in A.items()}
    k=min(d,key=d.get); return k,d[k]
cols={k:[] for k in A}
for c in comps:
    k,dd=col_of(c)
    if dd<24: cols[k].append(c)
out={}
for k,cs in cols.items():
    cs.sort(key=lambda c:(c['y0']+c['y1'])/2)
    # merge components whose vertical extents overlap or are within 2px
    merged=[]
    for c in cs:
        if merged and c['y0']<=merged[-1]['y1']+1:
            m=merged[-1]; m.update(y0=min(m['y0'],c['y0']),y1=max(m['y1'],c['y1']),x0=min(m['x0'],c['x0']),x1=max(m['x1'],c['x1']),area=m['area']+c['area'])
        else: merged.append(dict(c))
    out[k]=merged
    print(k,len(merged),[ (m['y0'],m['y1']-m['y0']) for m in merged])
json.dump(out,open('work/boxes_raw.json','w'))
