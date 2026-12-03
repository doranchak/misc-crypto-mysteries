# Show "blue minus red" for a region: blue ink stands out, brown marker/highlighter suppressed.
import sys
from PIL import Image
import numpy as np
A=np.array(Image.open('higher-resolution.webp').convert('RGB')).astype(float)
y0,y1,x0,x1,sc=map(int,sys.argv[2:7])
r,g,b=A[y0:y1,x0:x1,0],A[y0:y1,x0:x1,1],A[y0:y1,x0:x1,2]
v=(b-r)            # ink ~ +20..+60 ; white ~0 ; marker/highlighter negative
dark=255-(r+g+b)/3 # darkness
score=np.clip(v,0,None)*np.clip(dark/120,0,1.5)
s=np.clip(255-score*6,0,255).astype(np.uint8)
im=Image.fromarray(s).resize(((x1-x0)*sc,(y1-y0)*sc),Image.LANCZOS); im.save(sys.argv[1])
