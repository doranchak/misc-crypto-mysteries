"""Write a crop with a labelled pixel grid so reference holes can be located. usage: gridcrop.py img x0 y0 x1 y1 out [tick]"""
import sys, cv2
f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); out=sys.argv[6]; tick=int(sys.argv[7]) if len(sys.argv)>7 else 50
im=cv2.imread(f)[y0:y1,x0:x1].copy()
for x in range((x0//tick+1)*tick, x1, tick):
    cv2.line(im,(x-x0,0),(x-x0,y1-y0),(0,255,255) if x%(tick*2)==0 else (0,160,160),1)
    if x%(tick*2)==0: cv2.putText(im,str(x),(x-x0+2,12),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,255,255),1)
for y in range((y0//tick+1)*tick, y1, tick):
    cv2.line(im,(0,y-y0),(x1-x0,y-y0),(0,255,255) if y%(tick*2)==0 else (0,160,160),1)
    if y%(tick*2)==0: cv2.putText(im,str(y),(2,y-y0-2),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,255,255),1)
cv2.imwrite(out,im)
