# Try zxing-cpp on contrast-stretched, upscaled crops of the hidden QR
import sys
from PIL import Image
import numpy as np, cv2, zxingcpp
a=np.array(Image.open(sys.argv[1]))[...,0].astype(float)
found={}
for pad in (0,4,10,30):
  c=a[178-pad:250+pad,446-pad:513+pad]
  for lo,hi in ((0,3),(0,4),(0.5,2.5),(1,2.5),(0,2),(0.5,2)):
    s=np.clip((c-lo)/(hi-lo),0,1)*255
    for scale in (1,2,3,4,5,6,8,10):
      for interp in (cv2.INTER_CUBIC,cv2.INTER_LINEAR,cv2.INTER_LANCZOS4,cv2.INTER_NEAREST):
        big=cv2.resize(s.astype(np.uint8),None,fx=scale,fy=scale,interpolation=interp)
        for blur in (0,1,2):
          b=cv2.GaussianBlur(big,(0,0),blur*scale) if blur else big
          for bz in (zxingcpp.Binarizer.LocalAverage,zxingcpp.Binarizer.GlobalHistogram,zxingcpp.Binarizer.FixedThreshold):
            try:
              res=zxingcpp.read_barcodes(b,formats=zxingcpp.BarcodeFormat.QRCode,try_harder=True,binarizer=bz)
            except TypeError:
              res=zxingcpp.read_barcodes(b)
            for r in res:
              found[r.text]=found.get(r.text,0)+1
for k,v in found.items(): print(v,repr(k))
print('done',len(found))
