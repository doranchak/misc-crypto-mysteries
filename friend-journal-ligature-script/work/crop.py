import sys
from PIL import Image
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
for name in ['8attcdwd157i1','kvc6qjwd157i1']:
    im=Image.open(base+'img/'+name+'.jpeg').convert('L')
    a=np.array(im).astype(float)
    rows=np.where(a.mean(1)>128)[0]
    print(name, rows.min(), rows.max())
    strip=im.crop((0,rows.min(),1080,rows.max()+1))
    strip.save(base+'results/'+name+'_strip.png')
