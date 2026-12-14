# Contrast-enhanced, 5x zoomed crops of each line in ~3 chunks with x-ruler ticks (source px).
from PIL import Image, ImageDraw
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,586)],
   'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)]}
Z=6
for n,ls in L.items():
    A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    E=np.clip((A-120)/(235-120),0,1)**1.8*255
    im=Image.fromarray(E.astype(np.uint8))
    for i,(y0,y1) in enumerate(ls):
        y0=max(0,y0-5); y1=min(A.shape[0],y1+5)
        cols=np.where((A[y0:y1]<200).any(0))[0]
        x1=int(cols.max())+5
        chunk=250
        xs=list(range(0,x1,chunk))
        for k,xa in enumerate(xs):
            xb=min(x1,xa+chunk+20)
            c=im.crop((xa,y0,xb,y1)).resize(((xb-xa)*Z,(y1-y0)*Z),Image.BICUBIC).convert('RGB')
            canvas=Image.new('RGB',(c.size[0],c.size[1]+30),'white')
            canvas.paste(c,(0,0))
            d=ImageDraw.Draw(canvas)
            for x in range((xa//10)*10,xb,10):
                if x<xa: continue
                X=(x-xa)*Z
                d.line((X,c.size[1],X,c.size[1]+(12 if x%50==0 else 5)),fill=(255,0,0))
                if x%50==0: d.text((X+2,c.size[1]+12),str(x),fill=(255,0,0))
            canvas.save(base+'results/y_%s_%02d_%d.png'%(n[:4],i+1,k))
