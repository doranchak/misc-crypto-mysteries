# Cut one exemplar per glyph type: keep only ink components whose x-centroid lies in [x0,x1];
# frame is anchored to the line bottom so glyphs keep their baseline. Writes results/exemplars/*.png + a contact sheet.
import os, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8att':('8attcdwd157i1',[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,581)],1.2),
   'kvc6':('kvc6qjwd157i1',[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,440),(452,496),(525,560)],1.0)}
EX=[l.split() for l in open(base+'work/exemplars.txt') if l.strip() and not l.startswith('#')]
os.makedirs(base+'results/exemplars',exist_ok=True)
cache={}
meta={}
for e in EX:
    tok,img,li,x0,x1=e[:5]; raw=len(e)>5 and e[5]=='raw'
    li=int(li); x0=int(x0); x1=int(x1)
    n,ls,sc=L[img]
    if n not in cache: cache[n]=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    A=np.pad(cache[n],((0,0),(20,20)),constant_values=250.0); x0+=20; x1+=20
    if img=='kvc6': A[440:488,139:147]=255
    y0,y1=ls[li-1]
    yb=y1+3; ya=yb-int(round(40/sc)) if img=='kvc6' else yb-34
    pad=12
    sub=A[ya:yb, x0-pad:x1+pad]
    ink=sub<215
    lab,k=ndimage.label(ink,structure=np.ones((3,3)))
    keep=np.zeros_like(ink)
    for i in range(1,k+1):
        ys,xs=np.where(lab==i)
        cx=xs.mean()+x0-pad
        if x0<=cx<=x1 or tok=='_' or raw: keep|=(lab==i)
    # clip components to the range +-3 px
    m=0 if raw else 3
    keep[:, :max(0,pad-m)]=False; keep[:, pad+(x1-x0)+m:]=False
    out=np.where(keep, sub, 255.0)
    cols=np.where(keep.any(0))[0]
    if len(cols)==0: print('EMPTY',tok); continue
    out=out[:, cols.min():cols.max()+1]
    im=Image.fromarray(out.astype(np.uint8))
    if sc!=1.0: im=im.resize((int(round(im.size[0]*sc)),int(round(im.size[1]*sc))),Image.BICUBIC)
    # normalise all exemplars to height 40 (kvc6 scale)
    if im.size[1]!=40: im=im.resize((max(1,int(round(im.size[0]*40/im.size[1]))),40),Image.BICUBIC)
    fn=tok if tok!='_' else 'space'
    im.save(base+'results/exemplars/%s.png'%fn)
    meta[tok]={'img':n,'line':li,'x0':x0-20,'x1':x1-20,'w':im.size[0]}
json.dump(meta,open(base+'results/exemplars/meta.json','w'),indent=1)
# contact sheet
fnt=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
toks=[e[0] for e in EX]
Z=3; cw=34*Z
sheet=Image.new('L',(12*cw, ((len(toks)+11)//12)*(40*Z+24)),255)
d=ImageDraw.Draw(sheet)
for i,t in enumerate(toks):
    fn=t if t!='_' else 'space'
    if not os.path.exists(base+'results/exemplars/%s.png'%fn): continue
    g=Image.open(base+'results/exemplars/%s.png'%fn)
    g=g.resize((g.size[0]*Z,g.size[1]*Z),Image.BICUBIC)
    X=(i%12)*cw; Y=(i//12)*(40*Z+24)
    sheet.paste(g,(X+(cw-g.size[0])//2,Y+22))
    d.text((X+4,Y+2),t,font=fnt,fill=0)
    d.rectangle((X,Y,X+cw-1,Y+40*Z+23),outline=160)
sheet.save(sys.argv[1] if len(sys.argv)>1 else base+'results/exemplar_sheet.png')
