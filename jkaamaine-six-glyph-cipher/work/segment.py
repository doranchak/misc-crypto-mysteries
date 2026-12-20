import cv2, numpy as np, json, sys
sys.path.insert(0, '.')
from common import LINES
im=cv2.imread('../src/img.jpg')
b,g,r=[im[:,:,i].astype(int) for i in range(3)]
mask=(((b-r)>40)&(b>90)).astype(np.uint8)*255
mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
n,lab,st,cen=cv2.connectedComponentsWithStats(mask)
comps=[dict(x=int(st[i][0]),y=int(st[i][1]),w=int(st[i][2]),h=int(st[i][3]),a=int(st[i][4]),cx=float(cen[i][0]),cy=float(cen[i][1]),i=i) for i in range(1,n) if st[i][4]>400]
# line assignment: cluster by baseline-ish using y bottom relative to slope; iterative
comps.sort(key=lambda c:c['cx'])
# fit lines: use bottom y (y+h). group greedily by sorting on y-bottom minus slope*x
def classify(c):
    sub=(lab[c['y']:c['y']+c['h'], c['x']:c['x']+c['w']]==c['i']).astype(np.uint8)
    h,w=sub.shape
    return sub
best=None
for slope in np.linspace(-0.08,0.02,51):
    ys=sorted(((c['y']+c['h'])-slope*c['cx'],k) for k,c in enumerate(comps))
    # split at big gaps
    groups=[[ys[0]]]
    for a,bb in zip(ys,ys[1:]):
        if bb[0]-a[0]>120: groups.append([])
        groups[-1].append(bb)
    sizes=[len(gp) for gp in groups]
    if best is None or (len(groups)==5 and best[0]!=5) : best=(len(groups),slope,sizes,groups)
print(best[:3])
groups=best[3]
out=[]
for gp in groups:
    cs=sorted([comps[k] for _,k in gp], key=lambda c:c['cx'])
    hs=[c['h'] for c in cs]
    med=np.median(hs)
    line=''
    for c in cs:
        sub=(lab[c['y']:c['y']+c['h'], c['x']:c['x']+c['w']]==c['i'])
        h,w=sub.shape
        if w< h*0.45:
            t='s' if h<0.7*med else 'I'
        else:
            top=sub[:h//4].sum(); bot=sub[-h//4:].sum()
            left=sub[:,:w//3].sum(); right=sub[:,-w//3:].sum()
            vert_left = left>right
            if top>bot: t='G' if vert_left else 'T'
            else: t='L' if vert_left else 'J'
        line+=t
        c['t']=t
    out.append((line,cs))
for (line,cs),ref in zip(out,LINES):
    print(len(line),len(ref), line==ref)
    print(' seg',line); print(' ref',ref)
json.dump([[{k:c[k] for k in ('x','y','w','h','t')} for c in cs] for line,cs in out], open('../results/glyph_boxes_raw.json','w'))
