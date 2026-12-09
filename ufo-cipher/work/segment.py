#!/opt/homebrew/bin/python3.11
"""Word boxes: connected components -> nearest text line (by ink-weighted centre) -> split at the (n-1) widest x-gaps."""
import json, numpy as np
from PIL import Image
from scipy import ndimage
im=np.array(Image.open('../page.jpg').convert('L')).astype(float)
ink=im<150
ink[548:,:]=False            # below the divider: caducus / coordinates / symbols
ink[:, :28]=False
lab,n=ndimage.label(ink, structure=np.ones((3,3)))
objs=ndimage.find_objects(lab)
lines=[l.split() for l in open('transcription.txt').read().split('\n') if l.strip()]
# line centres from horizontal profile peaks (see notes); refined by k-means on component centres
centres=np.array([45,80,112,146,178,211,245,283,318,352,391,428,466,512],float)
comps=[]
for i,sl in enumerate(objs):
    ys,xs=sl; m=(lab[sl]==i+1); area=m.sum()
    if area<6: continue
    yy,xx=np.nonzero(m); cy=(yy+ys.start).mean(); 
    comps.append(dict(x0=xs.start,x1=xs.stop-1,y0=ys.start,y1=ys.stop-1,cy=cy,area=int(area)))
for it in range(5):
    assign=[int(np.argmin(abs(centres-c['cy']))) for c in comps]
    for k in range(len(centres)):
        cs=[c['cy'] for c,a in zip(comps,assign) if a==k]
        if cs: centres[k]=np.median(cs)
# the long divider stroke under line 13 is one huge component: drop components wider than 300px
out=[]
for k in range(len(centres)):
    cs=sorted([c for c,a in zip(comps,assign) if a==k and c['x1']-c['x0']<300], key=lambda c:c['x0'])
    # merge overlapping in x into clusters
    cl=[]
    for c in cs:
        if cl and c['x0']<=cl[-1]['x1']+1:
            d=cl[-1]; d['x1']=max(d['x1'],c['x1']); d['y0']=min(d['y0'],c['y0']); d['y1']=max(d['y1'],c['y1'])
        else: cl.append(dict(c))
    gaps=[(cl[i+1]['x0']-cl[i]['x1'],i) for i in range(len(cl)-1)]
    need=len(lines[k])-1
    cut=sorted(i for g,i in sorted(gaps,reverse=True)[:need])
    words=[]; s=0
    for i in cut+[len(cl)-1]:
        grp=cl[s:i+1]; s=i+1
        words.append([min(g['x0'] for g in grp),min(g['y0'] for g in grp),max(g['x1'] for g in grp),max(g['y1'] for g in grp)])
    sg=sorted([g for g,i in gaps],reverse=True)
    print(k,round(centres[k]),'n=%d'%len(lines[k]),'kept gaps',sg[:need],'next',sg[need:need+2])
    out.append([[int(v) for v in w] for w in words])
json.dump(out,open('wordboxes.json','w'))

# ---- manual rough regions (x0,y0,x1,y1) for lines the gap rule gets wrong; tightened to ink whose centre lies inside
OVR={0:[(175,25,405,66)],
     7:[(33,268,155,312),(170,268,250,312),(262,262,346,312),(356,262,456,312),(466,262,489,312),(490,262,655,312)],
     8:[(38,315,138,352),(145,312,195,350),(205,295,428,350),(440,294,518,330),(530,286,690,326)],
     9:[(38,348,178,382),(198,347,294,380),(312,338,454,372),(470,332,578,364),(594,328,650,360)],
     13:[(36,506,154,544),(176,510,218,544),(245,490,374,527),(388,488,446,528),(455,484,650,521)]}
def tighten(r):
    x0,y0,x1,y1=r; sel=[c for c in comps if x0<=(c['x0']+c['x1'])/2<=x1 and y0<=c['cy']<=y1 and c['x1']-c['x0']<300]
    return [min(c['x0'] for c in sel),min(c['y0'] for c in sel),max(c['x1'] for c in sel),max(c['y1'] for c in sel)]
for k,rs in OVR.items():
    assert len(rs)==len(lines[k]),k
    out[k]=[[int(v) for v in tighten(r)] for r in rs]
json.dump(out,open('wordboxes.json','w'))
print('overrides applied')
