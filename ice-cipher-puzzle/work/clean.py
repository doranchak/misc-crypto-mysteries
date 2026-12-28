import cv2,numpy as np,json,sys,math
ej,out,x0,y0,h=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]); thr=22
E=json.load(open(ej))
img=np.full((860,860,3),255,np.uint8)
a=2*h/math.sqrt(3)
for k in range(-2,30):
    for m in range(-2,30):
        x=x0+k*h; y=y0+m*a+(k%2)*a/2
        if 20<x<840 and 20<y<840: cv2.circle(img,(int(x),int(y)),2,(0,0,255),-1)
col={90:(0,0,0),30:(200,0,0),150:(0,140,0)}
for e in E:
    if e['med']>thr:
        p=tuple(int(round(c)) for c in e['p']); q=tuple(int(round(c)) for c in e['q'])
        cv2.line(img,p,q,col[e['th']],3)
cv2.imwrite(out,img)
