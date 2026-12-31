"""Template-match holes (several templates), NMS peaks, BFS lattice indexing with local basis.
usage: tmatch.py img x0 y0 x1 y1 name thr tx,ty[,tx,ty...] r"""
import os as _os
OUT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'out')
import sys, cv2, numpy as np, json
from scipy.spatial import cKDTree
f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); name=sys.argv[6]; thr=float(sys.argv[7])
tps=list(map(int,sys.argv[8].split(','))); R=int(sys.argv[9])
img=cv2.imread(f); g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32)
crop=g[y0:y1,x0:x1]
acc=None
for k in range(0,len(tps),2):
    tx,ty=tps[k],tps[k+1]
    t=g[ty-R:ty+R+1,tx-R:tx+R+1]
    m=cv2.matchTemplate(crop,t,cv2.TM_CCOEFF_NORMED)
    acc=m if acc is None else np.maximum(acc,m)
# NMS
pk=[]
mm=acc.copy()
while True:
    _,mx,_,loc=cv2.minMaxLoc(mm)
    if mx<thr: break
    pk.append((loc[0]+R+x0,loc[1]+R+y0,mx))
    cv2.circle(mm,loc,int(R*1.4),-1,-1)
pts=np.array([(p[0],p[1]) for p in pk],float); sc=np.array([p[2] for p in pk])
print(name,'peaks',len(pts))
json.dump(dict(pts=pts.tolist(),score=sc.tolist()),open(f'{OUT}/tm_{name}.json','w'))
ov=img.copy()
for (x,y),s in zip(pts,sc):
    cv2.circle(ov,(int(x),int(y)),R,(0,0,255),2); cv2.putText(ov,'%.2f'%s,(int(x)-14,int(y)+4),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,255,255),1)
cv2.imwrite(f'{OUT}/tm_{name}.jpg',ov[y0:y1,x0:x1])
