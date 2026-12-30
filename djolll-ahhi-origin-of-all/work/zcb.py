import cv2,numpy as np,sys
# zcb.py img out c y0 y1 ncols scale  (better-photo geometry)
o=cv2.imread(sys.argv[1],0)
c=float(sys.argv[3]); y0=int(sys.argv[4]); y1=int(sys.argv[5]); n=int(sys.argv[6]); s=float(sys.argv[7])
XT=[450,540,620,710,795,890,980,1075,1170,1260,1350,1440,1530,1615,1705,1785,1870,1960,2040,2110,2190,2270,2350,2430,2510,2580,2650]
def xt(c): return float(np.interp(c,range(1,28),XT,left=XT[0]+(c-1)*90,right=XT[-1]+(c-27)*72))
def yt(c): return 575+4.0*(c-1)
def lean(c): return -0.096+0.19*(c-1)/26
def X(c,y): return xt(c)+lean(c)*(y-yt(c))
a=c-0.6; b=c+n-1+0.6
src=np.float32([[X(a,y0),y0],[X(b,y0),y0],[X(b,y1),y1],[X(a,y1),y1]])
W=int((b-a)*80*s); H=int((y1-y0)*s)
M=cv2.getPerspectiveTransform(src,np.float32([[0,0],[W,0],[W,H],[0,H]]))
w=cv2.warpPerspective(o,M,(W,H),flags=cv2.INTER_CUBIC,borderValue=255).astype(np.float32)
bg=cv2.GaussianBlur(w,(0,0),25*s); d=np.clip(255-(bg-w)*2.6,0,255).astype(np.uint8)
cv2.imwrite(sys.argv[2],d)
