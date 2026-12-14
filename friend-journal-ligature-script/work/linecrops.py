from PIL import Image, ImageDraw
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,586)],
   'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)]}
for n,ls in L.items():
    im=Image.open(base+'results/'+n+'_strip.png').convert('L')
    for i,(y0,y1) in enumerate(ls):
        y0=max(0,y0-6); y1=min(im.size[1],y1+6)
        a=np.array(im)
        cols=np.where((a[y0:y1]<128).any(0))[0]
        x1=cols.max()+6
        for half,(xa,xb) in enumerate([(0,min(x1,560)),(500,x1)] if x1>560 else [(0,x1)]):
            c=im.crop((xa,y0,xb,y1))
            c=c.resize((c.size[0]*4,c.size[1]*4),Image.LANCZOS)
            c.save(base+'results/line_%s_%02d_%d.png'%(n[:4],i+1,half))
