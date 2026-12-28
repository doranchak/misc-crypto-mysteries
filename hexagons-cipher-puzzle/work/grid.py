# Sample every hex lattice cell: visible fraction inside the frame + colour
import numpy as np, json
from PIL import Image
a=np.array(Image.open('img/c893mesju5he1.png').convert('RGB')).astype(int)
H,W,_=a.shape
green=(a[:,:,1]>150)&(a[:,:,0]<80)
black=(a.sum(2)<40)
X0,HX,Y0,DY=64.92212779,24.25197496,79.50992281,41.99980595
R=2*HX/np.sqrt(3)
# inner frame
fx0,fx1,fy0,fy1=35,962,35,965
yy,xx=np.mgrid[0:H,0:W]
cells=[]
for r in range(-2,25):
    for h in range(-4,45):
        if (h+r)%2: continue
        cx=X0+HX*h; cy=Y0+DY*r
        # pointy-top hexagon test (shrunk 0.85 to avoid lines)
        x0=int(cx-R-2); x1=int(cx+R+2); y0=int(cy-R-2); y1=int(cy+R+2)
        sx=slice(max(x0,0),min(x1,W)); sy=slice(max(y0,0),min(y1,H))
        if sx.start>=sx.stop or sy.start>=sy.stop: continue
        dx=np.abs(xx[sy,sx]-cx); dy=np.abs(yy[sy,sx]-cy)
        full=(dx<=HX)&(dy<=R-dx/np.sqrt(3))
        k=0.85
        core=(dx<=HX*k)&(dy<=(R-dx/np.sqrt(3))*k)
        ins=(xx[sy,sx]>=fx0)&(xx[sy,sx]<fx1)&(yy[sy,sx]>=fy0)&(yy[sy,sx]<fy1)
        vis=(full&ins).sum()/full.sum()
        if vis<=0: continue
        g=(green[sy,sx]&core&ins).sum(); b=(black[sy,sx]&core&ins).sum()
        cells.append(dict(r=r,h=h,cx=round(cx,1),cy=round(cy,1),vis=round(float(vis),3),g=int(g),b=int(b),c='G' if g>b else 'B'))
json.dump(cells,open('results/cells.json','w'),indent=0)
rows=sorted(set(c['r'] for c in cells))
for r in rows:
    rc=sorted([c for c in cells if c['r']==r],key=lambda c:c['h'])
    print(f'{r:3d}', ' '*(0 if rc[0]['h']%2==0 else 1)+' '.join((c['c'] if c['vis']>0.99 else c['c'].lower()) for c in rc), [round(c['vis'],2) for c in rc if c['vis']<0.99])
# ambiguity check
amb=[c for c in cells if min(c['g'],c['b'])>0.05*max(c['g'],c['b'])]
print('ambiguous',len(amb),[(c['r'],c['h'],c['g'],c['b']) for c in amb][:20])
