import cv2,numpy as np,sys
# usage: rectify.py src ref out scale [refcrop x0 y0 x1 y1]
src=cv2.imread(sys.argv[1],cv2.IMREAD_UNCHANGED); ref=cv2.imread(sys.argv[2])
if src.ndim==3 and src.shape[2]==4:
    a=src[:,:,3:]/255.0; src=(src[:,:,:3]*a).astype(np.uint8)
out=sys.argv[3]; s=float(sys.argv[4])
x0,y0,x1,y1=[int(v) for v in sys.argv[5:9]]
refc=ref[y0:y1,x0:x1]; refc=cv2.resize(refc,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
sift=cv2.SIFT_create(8000)
g1=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY); g2=cv2.cvtColor(refc,cv2.COLOR_BGR2GRAY)
cl=cv2.createCLAHE(3.0,(8,8)); g1=cl.apply(g1); g2=cl.apply(g2)
k1,d1=sift.detectAndCompute(g1,None); k2,d2=sift.detectAndCompute(g2,None)
m=cv2.BFMatcher().knnMatch(d1,d2,k=2)
good=[a for a,b in m if a.distance<0.75*b.distance]
p1=np.float32([k1[a.queryIdx].pt for a in good]); p2=np.float32([k2[a.trainIdx].pt for a in good])
H,mask=cv2.findHomography(p1,p2,cv2.RANSAC,4.0)
print('kp',len(k1),len(k2),'good',len(good),'inliers',int(mask.sum()))
w=cv2.warpPerspective(src,H,(refc.shape[1],refc.shape[0]),flags=cv2.INTER_CUBIC)
cv2.imwrite(out,w); np.save(out+'.H.npy',H)
