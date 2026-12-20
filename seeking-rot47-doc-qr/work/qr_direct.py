# Try OpenCV detectors directly on contrast-stretched, upscaled crops of the hidden QR
import sys
from PIL import Image
import numpy as np, cv2
a=np.array(Image.open(sys.argv[1]))[...,0].astype(float)
dets=[('contour',cv2.QRCodeDetector()),('aruco',cv2.QRCodeDetectorAruco())]
found={}
for pad in (0,4,10):
  c=a[178-pad:250+pad,446-pad:513+pad]
  for lo,hi in ((0,3),(0,4),(0.5,2.5),(1,2.5),(0,2)):
    s=np.clip((c-lo)/(hi-lo),0,1)*255
    for scale in (3,4,5,6,8,10,12):
      for interp in (cv2.INTER_CUBIC,cv2.INTER_LINEAR,cv2.INTER_LANCZOS4,cv2.INTER_AREA):
        big=cv2.resize(s.astype(np.uint8),None,fx=scale,fy=scale,interpolation=interp)
        for blur in (0,3,5):
          b=cv2.GaussianBlur(big,(blur*scale|1,blur*scale|1),0) if blur else big
          for name,d in dets:
            try:
              r,pts,_=d.detectAndDecode(cv2.copyMakeBorder(b,30,30,30,30,cv2.BORDER_CONSTANT,value=255))
            except cv2.error:
              r=''
            if r:
              found[r]=found.get(r,0)+1
for k,v in found.items(): print(v,repr(k))
print('done',len(found))
