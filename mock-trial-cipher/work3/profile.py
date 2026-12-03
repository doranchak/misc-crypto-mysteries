from PIL import Image
import numpy as np
im=np.array(Image.open('higher-resolution.webp').convert('RGB')).astype(int)
r,g,b=im[...,0],im[...,1],im[...,2]
ink=(b-r>40)&(b>60)
sub=ink[250:2080,290:1430]
prof=sub.sum(1)
out=[]
for y in range(0,len(prof),6):
    out.append(f"{y+250}:{prof[y:y+6].sum()}")
for i in range(0,len(out),12): print(' '.join(out[i:i+12]))
