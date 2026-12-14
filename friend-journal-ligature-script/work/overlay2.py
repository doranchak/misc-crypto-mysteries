# Draw aligned glyph boxes with their letters, per line chunk, for checking.
import json
from PIL import Image, ImageDraw, ImageFont
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
al=json.load(open(base+'results/alignment.json'))['lines']
Z=3
fnt=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',15)
for n in al:
    A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    E=np.clip((A-120)/(235-120),0,1)**1.5*255
    im=Image.fromarray(E.astype(np.uint8))
    for li,l in enumerate(al[n]):
        y0,y1=l['y0'],l['y1']; g=l['glyphs']
        x1=g[-1][2]+3
        for k,xa in enumerate(range(0,x1,540)):
            xb=min(x1,xa+540)
            c=im.crop((xa,y0,xb,y1)).resize(((xb-xa)*Z,(y1-y0)*Z),Image.BICUBIC).convert('RGB')
            cv=Image.new('RGB',(c.size[0],c.size[1]+24),'white'); cv.paste(c,(0,24)); d=ImageDraw.Draw(cv)
            for i,(t,a,b) in enumerate(g):
                if b<=xa or a>=xb: continue
                col=(220,0,0) if i%2==0 else (0,0,220)
                if t=='_': col=(0,160,0)
                d.rectangle(((a-xa)*Z,24,(b-xa)*Z-1,cv.size[1]-1),outline=col)
                if t!='_': d.text(((a-xa)*Z+2,2),t,font=fnt,fill=col)
            cv.save(base+'results/al_%s_%02d_%d.png'%(n[:4],li+1,k))
