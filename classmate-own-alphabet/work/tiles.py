"""tiles.py out.png name:x:y[:w:h] ... -- side-by-side normalised glyph tiles for comparison"""
import sys, cv2, numpy as np
g=cv2.imread('src/user-supplied/whiteboard_original.jpg',0)
tiles=[]
for spec in sys.argv[2:]:
    p=spec.split(':'); k=p[0]; x,y=int(p[1]),int(p[2]); w=int(p[3]) if len(p)>3 else 70; h=int(p[4]) if len(p)>4 else 75
    t=g[y-h-40:y+h+40,x-w-40:x+w+40].astype(np.float32)
    bg=cv2.GaussianBlur(cv2.dilate(t,np.ones((15,15),np.uint8)),(0,0),12)
    n=np.clip(t/np.maximum(bg,1),0,1); lo,hi=np.percentile(n,1),np.percentile(n,60)
    n=(np.clip((n-lo)/(hi-lo+1e-6),0,1)*255).astype(np.uint8)[40:-40,40:-40]
    n=cv2.resize(n,(140,150))
    n=cv2.copyMakeBorder(n,18,2,2,2,cv2.BORDER_CONSTANT,value=255)
    cv2.putText(n,k,(2,14),cv2.FONT_HERSHEY_SIMPLEX,0.4,0,1)
    tiles.append(n)
cv2.imwrite(sys.argv[1],np.hstack(tiles))
