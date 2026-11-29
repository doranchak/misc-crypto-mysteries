import cv2, numpy as np, json
clean = cv2.imread('clean.png',0)
sk = cv2.imread('skel.png',0)
# dilate skeleton a bit so LSD sees a thin bright stroke
img = cv2.dilate(sk, np.ones((3,3),np.uint8))
lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
lines,w,p,n = lsd.detect(img)
print(len(lines))
segs=[]
L2 = lines.reshape(-1,4)
for l in L2:
    x1,y1,x2,y2 = map(float,l)
    L = np.hypot(x2-x1,y2-y1)
    if L>=14: segs.append((x1,y1,x2,y2,L))
print(len(segs))
json.dump(segs,open('lsd_segs.json','w'))
# draw
vis = cv2.cvtColor((clean*0.4).astype(np.uint8),cv2.COLOR_GRAY2BGR)
for x1,y1,x2,y2,L in segs:
    cv2.line(vis,(int(x1),int(y1)),(int(x2),int(y2)),(0,255,0),1)
cv2.imwrite('lsd_vis.png',vis[0:520,0:1100])
