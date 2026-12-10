# Extract the large 'Area for Game' outline from the 1990 scan.  usage: python3 blob.py 9
import cv2, numpy as np, json, sys
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
im=cv2.imread(ROOT+'img/note_times1990_scan.jpg',0)
bw=(im<140).astype(np.uint8)
# restrict to map half
bw[:, 720:]=0
n,lab,st,cen=cv2.connectedComponentsWithStats(bw,8)
# component at blob left edge
cands=[(st[i,cv2.CC_STAT_AREA],i) for i in range(1,n)]
# find component touching x~165-170,y~600
ys,xs=np.where(bw[560:640,150:190]); 
ids=set(lab[560+ys,150+xs]); print('ids',ids)
cid=None
comp=np.isin(lab,list(ids)).astype(np.uint8)*255
# include all components overlapping the blob bbox (outline pieces)
for i in range(1,n):
    x,y,w_,h_,a=st[i]
    if a>150 and x>140 and y>355 and x+w_<680 and y+h_<1020: comp[lab==i]=255

# close small gaps
comp=cv2.dilate(comp,np.ones((int(sys.argv[1]),int(sys.argv[1])),np.uint8))
ff=comp.copy(); h,w=ff.shape; mask=np.zeros((h+2,w+2),np.uint8)
cv2.floodFill(ff,mask,(5,5),128)
region=((ff!=128)).astype(np.uint8)*255
D=int(sys.argv[1]); region=cv2.erode(region,np.ones((D,D),np.uint8))
region[:355,:]=0  # drop triangle
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))
region=cv2.morphologyEx(region,cv2.MORPH_OPEN,k)
n2,lab2,st2,_=cv2.connectedComponentsWithStats(region,8)
big=1+np.argmax(st2[1:,cv2.CC_STAT_AREA]); region=(lab2==big).astype(np.uint8)*255
cnts,_=cv2.findContours(region,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
c=max(cnts,key=cv2.contourArea)[:,0,:]
print('area',cv2.contourArea(c[:,None,:]),'npts',len(c))
cv2.imwrite(ROOT+'results/blob_region.png',region)
vis=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR); cv2.drawContours(vis,[c[:,None,:]],-1,(0,0,255),2)
cv2.imwrite(ROOT+'results/blob_contour_vis.png',vis[100:1150,0:720])
json.dump(c.tolist(),open(ROOT+'results/blob_contour.json','w'))
