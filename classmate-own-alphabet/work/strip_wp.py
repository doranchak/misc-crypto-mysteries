"""strip_wp.py name x0,y0 x1,y1 ... -- straightened line strip along manual waypoints -> results/lines/<name>.png"""
import sys, cv2, numpy as np
name=sys.argv[1]; wp=[tuple(map(int,p.split(','))) for p in sys.argv[2:]]
g=cv2.imread('src/user-supplied/whiteboard_original.jpg',0).astype(np.float32)
bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((15,15),np.uint8)),(0,0),12)
n=np.clip(g/np.maximum(bg,1),0,1)
xs=[p[0] for p in wp]; ys=[p[1] for p in wp]; hh=80
cols=[n[int(np.interp(x,xs,ys))-hh:int(np.interp(x,xs,ys))+hh, x] for x in range(xs[0],xs[-1])]
s=np.stack(cols,1); lo,hi=np.percentile(s,1),np.percentile(s,60)
cv2.imwrite(f'results/lines/{name}.png',(np.clip((s-lo)/(hi-lo+1e-6),0,1)*255).astype(np.uint8))
