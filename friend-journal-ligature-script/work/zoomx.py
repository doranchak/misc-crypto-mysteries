# zoom a specific region: args img line(1-based) x0 x1 out [Z]
import sys
from PIL import Image
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8att':('8attcdwd157i1',[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,586)]),
   'kvc6':('kvc6qjwd157i1',[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)])}
n,ls=L[sys.argv[1]]
li=int(sys.argv[2])-1; x0=int(sys.argv[3]); x1=int(sys.argv[4]); out=sys.argv[5]; Z=int(sys.argv[6]) if len(sys.argv)>6 else 12
A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
y0,y1=ls[li]; y0-=5; y1+=5
E=np.clip((A-100)/(240-100),0,1)*255
im=Image.fromarray(E.astype(np.uint8)).crop((x0,y0,x1,y1))
im=im.resize((im.size[0]*Z,im.size[1]*Z),Image.BICUBIC)
im.save(out)
