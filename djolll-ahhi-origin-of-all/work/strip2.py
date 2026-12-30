import cv2, numpy as np, sys
# strip2.py img out c0 ncols [dxt dxb ybot]
img=cv2.imread(sys.argv[1],0)
c0=float(sys.argv[3]); n=int(sys.argv[4])
dxt=float(sys.argv[5]) if len(sys.argv)>5 else 0
dxb=float(sys.argv[6]) if len(sys.argv)>6 else 0
ybot=float(sys.argv[7]) if len(sys.argv)>7 else 3990
XT=[450,540,620,710,795,890,980,1075,1170,1260,1350,1440,1530,1615,1705,1785,1870,1960,2040,2110,2190,2270,2350,2430,2510,2580,2650]
def xt(c):
    return float(np.interp(c,range(1,28),XT,left=XT[0]+(c-1)*90,right=XT[-1]+(c-27)*72))
def yt(c): return 575+4.0*(c-1)
def lean(c): return -0.096+0.19*(c-1)/26
def X(c,y): return xt(c)+lean(c)*(y-yt(c))
a=c0-0.55; b=c0+n-1+0.55
ytop=min(yt(a),yt(b))-70
src=np.float32([[X(a,ytop)+dxt,ytop],[X(b,ytop)+dxt,ytop],[X(b,ybot)+dxb,ybot],[X(a,ybot)+dxb,ybot]])
W=int(110*(n+1.1)); H=int((ybot-ytop)*1.0)
dst=np.float32([[0,0],[W,0],[W,H],[0,H]])
M=cv2.getPerspectiveTransform(src,dst)
out=cv2.warpPerspective(img,M,(W,H),borderValue=255)
k=3
for i in range(k):
    cv2.imwrite('%s_%d.jpg'%(sys.argv[2],i+1),out[max(0,i*H//k-60):min(H,(i+1)*H//k+60)])
