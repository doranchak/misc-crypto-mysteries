import cv2, numpy as np, sys
# ostrip.py img out c0 ncols dxt dxb  -- original photo model
img=cv2.imread(sys.argv[1],0)
c0=float(sys.argv[3]); n=int(sys.argv[4])
dxt=float(sys.argv[5]) if len(sys.argv)>5 else 0
dxb=float(sys.argv[6]) if len(sys.argv)>6 else 0
ybot=float(sys.argv[7]) if len(sys.argv)>7 else 3995
XT=[370,455,535,620,710,795,885,980,1075,1160,1250,1335,1420,1495,1585,1660,1750,1830,1895,1975,2050,2130,2210,2280,2360,2420,2490]
def xt(c): return float(np.interp(c,range(1,28),XT,left=XT[0]+(c-1)*85,right=XT[-1]+(c-27)*70))
def yt(c): return 775+3.5*(c-1)-60
# bottom x at y=3930 (last row): estimated from bottom crop
XB=[290,380,500,610,720,840,940,1050,1150,1260,1360,1460]
def lean(c):
    if c<=12: xb=float(np.interp(c,range(1,13),XB,left=XB[0]+(c-1)*105))
    else: xb=XB[-1]+(c-12)*100
    return (xb-xt(c))/(3930-yt(c))
def X(c,y): return xt(c)+lean(c)*(y-yt(c))
a=c0-0.55; b=c0+n-1+0.55
ytop=min(yt(a),yt(b))-40
src=np.float32([[X(a,ytop)+dxt,ytop],[X(b,ytop)+dxt,ytop],[X(b,ybot)+dxb,ybot],[X(a,ybot)+dxb,ybot]])
W=int(120*(n+1.1)); H=int((ybot-ytop)*1.1)
dst=np.float32([[0,0],[W,0],[W,H],[0,H]])
M=cv2.getPerspectiveTransform(src,dst)
out=cv2.warpPerspective(img,M,(W,H),borderValue=255)
k=3
for i in range(k):
    cv2.imwrite('%s_%d.jpg'%(sys.argv[2],i+1),out[max(0,i*H//k-60):min(H,(i+1)*H//k+60)])
