import cv2, numpy as np, json, sys
tag=sys.argv[1]
r=cv2.imread(tag+'_rot.png')
g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY)
# dark pencil, low saturation
hsv=cv2.cvtColor(r,cv2.COLOR_BGR2HSV)
dark=((g<125)&(hsv[:,:,1]<80)).astype(np.uint8)
lines=json.load(open(tag+'_lines.json'))
X0,X1=lines['x0'],lines['x1']
out=[]
for i,(a,b) in enumerate(lines['lines']):
    (xa,ya),(xb,yb)=a,b
    pts=[]
    for x in range(X0,X1,60):
        yc=ya+(yb-ya)*(x-xa)/(xb-xa)
        lo,hi=int(yc-45),int(yc+45)
        # horizontal-ish stem: count dark pixels in rows over a 60px window, require long runs
        win=dark[lo:hi,x:x+60]
        rows=win.sum(1)
        if rows.max()>45:
            pts.append((x+30,lo+int(np.argmax(rows))))
    pts=np.array(pts)
    if len(pts)>4:
        A=np.vstack([pts[:,0],np.ones(len(pts))]).T
        m,c=np.linalg.lstsq(A,pts[:,1],rcond=None)[0]
        # robust refit
        res=np.abs(pts[:,1]-(m*pts[:,0]+c)); keep=res<12
        m,c=np.linalg.lstsq(A[keep],pts[keep,1],rcond=None)[0]
    else:
        m=(yb-ya)/(xb-xa); c=ya-m*xa
    xs=np.arange(X0,X1).astype(np.float32)
    H=110
    mapx=np.tile(xs,(2*H,1))
    mapy=(m*xs+c)[None,:]+np.arange(-H,H)[:,None]
    strip=cv2.remap(r,mapx.astype(np.float32),mapy.astype(np.float32),cv2.INTER_LINEAR)
    cv2.imwrite('%s_L%02d.png'%(tag,i+1),strip)
    out.append((i+1,round(m,4),round(c,1),len(pts)))
print(out)
