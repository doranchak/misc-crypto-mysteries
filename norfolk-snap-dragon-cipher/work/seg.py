# Ink mask for the sheet. Usage: python3.11 -I seg.py ../sheet.jpg ink.npy mask.png  (then boxes.py)
import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
img=Image.open(sys.argv[1]).convert('RGB')
img=img.resize((2000,1500))
im=np.asarray(img).astype(float)
R,G,B=im[...,0],im[...,1],im[...,2]
gray=(R+G+B)/3
bg=ndi.median_filter(gray,size=25)
diff=bg-gray
blu=B-(R+G)/2
ink=(diff>40)&(blu>-5)
ink=ndi.binary_opening(ink,iterations=1)
np.save(sys.argv[2],ink)
Image.fromarray((ink*255).astype(np.uint8)).save(sys.argv[3])
