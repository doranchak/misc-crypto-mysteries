"""Dark-blob detection + lattice indexing with automatically estimated (skewed) basis.
usage: blobs2.py img thresh name [amin amax ks]"""
import os as _os
OUT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'out')
import sys, cv2, numpy as np, json
from scipy.spatial import cKDTree
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dotcode_decode import decode_grid
f=sys.argv[1]; T=int(sys.argv[2]); name=sys.argv[3]
amin=float(sys.argv[4]) if len(sys.argv)>4 else 0.35; amax=float(sys.argv[5]) if len(sys.argv)>5 else 2.5; KS=int(sys.argv[6]) if len(sys.argv)>6 else 5
img=cv2.imread(f); g=cv2.GaussianBlur(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(5,5),0)
bw=cv2.morphologyEx((g<T).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(KS,KS)))
n,lab,st,cen=cv2.connectedComponentsWithStats(bw)
ar=st[1:,4]; med=np.median(ar[ar>30])
pts=np.array([cen[i] for i in range(1,n) if amin*med<=st[i,4]<=amax*med and 0.5<st[i,2]/st[i,3]<2 and st[i,4]/(st[i,2]*st[i,3])>0.5])
t=cKDTree(pts); d,idx=t.query(pts,k=5); nn=np.median(d[:,1])
vec=[]
for i in range(len(pts)):
    for j,dd in zip(idx[i,1:],d[i,1:]):
        if dd<1.35*nn:
            v=pts[j]-pts[i]
            if v[0]<0 or (v[0]==0 and v[1]<0): v=-v
            vec.append(v)
vec=np.array(vec); ang=np.arctan2(vec[:,1],vec[:,0])
# two clusters of directions (diagonals): split by angle sign relative to median
k1=vec[ang<np.median(ang)]; k2=vec[ang>=np.median(ang)]
d1=np.median(k1,axis=0); d2=np.median(k2,axis=0)   # d1 ~ up-right (1,-1), d2 ~ down-right (1,1)
U=(d1+d2)/2; V=(d2-d1)/2
print(name,'blobs',len(pts),'U',U.round(1),'V',V.round(1))
M=np.array([U,V]).T; Minv=np.linalg.inv(M)
start=int(np.argmin(pts@np.array([1,1])))
coord={start:(0,0)}; q=[start]
while q:
    i=q.pop(0); ci,ri=coord[i]
    for j in t.query_ball_point(pts[i],2.3*nn):
        if j in coord: continue
        ab=Minv@(pts[j]-pts[i]); a,b=np.round(ab).astype(int)
        if np.abs(ab-[a,b]).max()<0.3 and (a+b)%2==0 and (a or b):
            coord[j]=(ci+a,ri+b); q.append(j)
cs=np.array(list(coord.values())); cmin=cs.min(0)
coord={k:(v[0]-cmin[0],v[1]-cmin[1]) for k,v in coord.items()}
cs=np.array(list(coord.values())); W,H=cs.max(0)+1
print('indexed',len(coord),'of',len(pts),'extent',W,'x',H)
grid=[[0]*W for _ in range(H)]
for c,r in coord.values(): grid[r][c]=1
for r in grid: print(''.join('#' if v else '.' for v in r))
res=decode_grid(grid); print('DECODE',repr(res['text']),res['status'],'mask',res['mask'],'bad',res['bad_patterns'])
json.dump(dict(grid=grid),open(f'{OUT}/b2_{name}.json','w'))
ov=img.copy()
for i,p in enumerate(pts):
    cv2.circle(ov,(int(p[0]),int(p[1])),int(nn*0.3),(0,0,255) if i in coord else (255,0,255),2)
    if i in coord: cv2.putText(ov,'%d,%d'%coord[i],(int(p[0])-12,int(p[1])+4),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,255,255),1)
cv2.imwrite(f'{OUT}/b2_{name}.jpg',ov)
