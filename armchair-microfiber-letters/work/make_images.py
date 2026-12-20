# Build report images from src/29rbci42tekh1.jpg (the real photo).
import sys, cv2, numpy as np
src=sys.argv[1]; out=sys.argv[2]
im=cv2.imread(src); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
def dog(s1,s2):
    d=cv2.GaussianBlur(g,(0,0),s1)-cv2.GaussianBlur(g,(0,0),s2)
    lo,hi=np.percentile(d,0.5),np.percentile(d,99.5)
    return np.clip((d-lo)/(hi-lo)*255,0,255).astype(np.uint8)
e=dog(2.2,14)
cv2.imwrite(out+'/enhanced.png',e)
cv2.imwrite(out+'/enhanced_mirror.png',e[:,::-1])
cv2.imwrite(out+'/enhanced_rot180.png',e[::-1,::-1])
cv2.imwrite(out+'/photo.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,92])
# grid version for picking coordinates
gr=cv2.cvtColor(e,cv2.COLOR_GRAY2BGR)
for x in range(0,g.shape[1],50):
    cv2.line(gr,(x,0),(x,g.shape[0]),(0,0,255) if x%100==0 else (0,160,255),1)
    if x%100==0: cv2.putText(gr,str(x),(x+2,12),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,0,255),1)
for y in range(0,g.shape[0],50):
    cv2.line(gr,(0,y),(g.shape[1],y),(255,0,0) if y%100==0 else (255,160,0),1)
    if y%100==0: cv2.putText(gr,str(y),(2,y-2),cv2.FONT_HERSHEY_SIMPLEX,0.35,(255,0,0),1)
cv2.imwrite(sys.argv[3],gr)
