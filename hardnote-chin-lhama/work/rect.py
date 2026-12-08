import cv2,numpy as np,sys
im=cv2.imread('stack_mean.png')
src=np.float32([[600,205],[2150,232],[2200,862],[400,834]])
W,H=2400,900; m=80
dst=np.float32([[m,m],[W+m,m],[W+m,H+m],[m,H+m]])
M=cv2.getPerspectiveTransform(src,dst)
r=cv2.warpPerspective(im,M,(W+2*m,H+2*m),flags=cv2.INTER_CUBIC)
b=cv2.GaussianBlur(r,(0,0),2.5); r=cv2.addWeighted(r,1.9,b,-0.9,0)
cv2.imwrite('rect.png',r)
np.save('M.npy',M)
d=r.copy()
for y in range(0,H+2*m,60): cv2.line(d,(0,y),(W+2*m,y),(0,200,0),1); cv2.putText(d,str(y),(2,y+14),0,0.5,(0,150,0),1)
for x in range(0,W+2*m,200): cv2.line(d,(x,0),(x,H+2*m),(0,0,255),1); cv2.putText(d,str(x),(x+2,14),0,0.5,(0,0,255),1)
cv2.imwrite('rect_grid.png',cv2.resize(d,None,fx=0.75,fy=0.75))
