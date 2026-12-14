import json, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
seg=json.load(open(base+'results/'+sys.argv[1]))
Z=5
fnt=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16)
for n in seg:
    A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    E=np.clip((A-120)/(235-120),0,1)**1.8*255
    im=Image.fromarray(E.astype(np.uint8))
    for li,l in enumerate(seg[n]):
        y0,y1=l['y0'],l['y1']
        bx=l['boxes']
        x1=max(b[1] for b in bx)+4
        chunk=360
        for k,xa in enumerate(range(0,x1,chunk)):
            xb=min(x1,xa+chunk)
            c=im.crop((xa,y0,xb,y1)).resize(((xb-xa)*Z,(y1-y0)*Z),Image.BICUBIC).convert('RGB')
            canvas=Image.new('RGB',(c.size[0],c.size[1]+40),'white'); canvas.paste(c,(0,20))
            d=ImageDraw.Draw(canvas)
            for i,b in enumerate(bx):
                cx=(b[0]+b[1])/2
                if not (xa<=cx<xb): continue
                col=(255,0,0) if i%2==0 else (0,0,255)
                d.rectangle(((b[0]-xa)*Z,20+b[2]*Z,(b[1]-xa)*Z-1,20+b[3]*Z-1),outline=col)
                d.text(((b[0]-xa)*Z+2,(0 if i%2==0 else c.size[1]+20)),str(i),font=fnt,fill=col)
            canvas.save(base+'results/ov_%s_%02d_%d.png'%(n[:4],li+1,k))
