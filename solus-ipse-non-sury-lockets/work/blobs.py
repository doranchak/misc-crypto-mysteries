"""Dark-blob centroids + BFS lattice indexing (handles perspective): usage blobs.py img x0 y0 x1 y1 thresh name"""
import os as _os
OUT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'out')
import sys, cv2, numpy as np, json
from scipy.spatial import cKDTree
f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); T=int(sys.argv[6]); name=sys.argv[7]
KS=int(sys.argv[10]) if len(sys.argv)>10 else 3
amin=float(sys.argv[8]) if len(sys.argv)>8 else 0.3; amax=float(sys.argv[9]) if len(sys.argv)>9 else 3.0
img=cv2.imread(f); g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[y0:y1,x0:x1]
g=cv2.GaussianBlur(g,(5,5),0)
bw=(g<T).astype(np.uint8)
bw=cv2.morphologyEx(bw,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(KS,KS)))
n,lab,st,cen=cv2.connectedComponentsWithStats(bw)
areas=st[1:,4]; med=np.median(areas[areas>50]) if (areas>50).any() else 100
pts=[]
for i in range(1,n):
    a=st[i,4]; w=st[i,2]; h=st[i,3]
    if amin*med<=a<=amax*med and 0.5<w/h<2 and a/(w*h)>0.5: pts.append(cen[i]+[x0,y0])
pts=np.array(pts)
print(name,'blobs',len(pts),'median area',med)
t=cKDTree(pts); d,idx=t.query(pts,k=2); nn=np.median(d[:,1])
# BFS: diagonal neighbours at ~nn distance get (+-1,+-1)
start=int(np.argmin(pts[:,0]+pts[:,1]))
coord={start:(0,0)}; queue=[start]
# reference basis estimate from global median of diagonal vectors
while queue:
    i=queue.pop(0); ci,ri=coord[i]
    for j in t.query_ball_point(pts[i], 2.4*nn):
        if j in coord: continue
        v=pts[j]-pts[i]
        # local basis: estimate via known neighbours of i
        du=np.array([nn/np.sqrt(2)*1.0,0]); 
        # use global approx: columns along +x, rows along +y (small rotation)
        c=ci+v[0]/(nn/np.sqrt(2)); r=ri+v[1]/(nn/np.sqrt(2))
        cr,rr=round(c),round(r)
        if abs(c-cr)<0.3 and abs(r-rr)<0.3 and (cr+rr)%2==(0) and np.hypot(*v)<1.6*nn:
            coord[j]=(cr,rr); queue.append(j)
cs=np.array([coord[i] for i in coord]); 
print('indexed',len(coord),'of',len(pts),'col range',cs[:,0].min(),cs[:,0].max(),'row range',cs[:,1].min(),cs[:,1].max())
json.dump(dict(pts=pts.tolist(),coord={int(k):v for k,v in coord.items()}),open(f'{OUT}/blobs_{name}.json','w'))
ov=img.copy()
for i,p in enumerate(pts):
    col=(0,0,255) if i in coord else (255,0,255)
    cv2.circle(ov,(int(p[0]),int(p[1])),int(nn*0.3),col,2)
    if i in coord: cv2.putText(ov,'%d,%d'%coord[i],(int(p[0])-12,int(p[1])+4),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,255,255),1)
cv2.imwrite(f'{OUT}/blobs_{name}.jpg',ov[y0:y1,x0:x1])
