# Cut every text line of both strips into results/lines/ for the report.
import os
from PIL import Image
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,440),(452,496),(525,560)],
   '8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,581)]}
os.makedirs(base+'results/lines',exist_ok=True)
for n,ls in L.items():
    im=Image.open(base+'results/'+n+'_strip.png').convert('L')
    for i,(y0,y1) in enumerate(ls):
        c=im.crop((0,max(0,y0-7),1080,min(im.size[1]-1,y1+5)))
        c.save(base+'results/lines/%s_%02d.png'%(n,i+1),optimize=True)
print('ok')
