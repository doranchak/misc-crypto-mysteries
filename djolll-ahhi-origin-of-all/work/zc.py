import cv2,numpy as np,sys
# zc.py img out c y0 y1 ncols scale  (original-photo geometry; crop follows column lean)
o=cv2.imread(sys.argv[1],0)
c=float(sys.argv[3]); y0=int(sys.argv[4]); y1=int(sys.argv[5]); n=int(sys.argv[6]); s=float(sys.argv[7])
XT=[370,455,535,620,710,795,885,980,1075,1160,1250,1335,1420,1495,1585,1660,1750,1830,1895,1975,2050,2130,2210,2280,2360,2420,2490]
def xt(c): return float(np.interp(c,range(1,28),XT,left=XT[0]+(c-1)*85,right=XT[-1]+(c-27)*70))
def yt(c): return 775+3.5*(c-1)-60
def lean(c): xb=1480+(c-12)*101; return (xb-xt(c))/(3930-yt(c))
def X(c,y): return xt(c)+lean(c)*(y-yt(c))
a=c-0.6; b=c+n-1+0.6
src=np.float32([[X(a,y0),y0],[X(b,y0),y0],[X(b,y1),y1],[X(a,y1),y1]])
W=int((b-a)*80*s); H=int((y1-y0)*s)
M=cv2.getPerspectiveTransform(src,np.float32([[0,0],[W,0],[W,H],[0,H]]))
w=cv2.warpPerspective(o,M,(W,H),flags=cv2.INTER_CUBIC,borderValue=255).astype(np.float32)
bg=cv2.GaussianBlur(w,(0,0),25*s); d=np.clip(255-(bg-w)*2.6,0,255).astype(np.uint8)
cv2.imwrite(sys.argv[2],d)
