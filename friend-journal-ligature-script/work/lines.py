# find text lines in each strip, save each line upscaled
import sys
from PIL import Image
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
for name in ['8attcdwd157i1','kvc6qjwd157i1']:
    im=Image.open(base+'results/'+name+'_strip.png').convert('L')
    a=255-np.array(im).astype(float)
    a[a<60]=0
    prof=a.sum(1)
    ink=prof>200
    # find runs
    runs=[];start=None
    for y,v in enumerate(ink):
        if v and start is None: start=y
        if not v and start is not None:
            runs.append((start,y)); start=None
    if start is not None: runs.append((start,len(ink)))
    print(name, runs)
