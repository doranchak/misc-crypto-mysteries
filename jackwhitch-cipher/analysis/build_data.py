import cv2, numpy as np, json, base64
from stroke_fit import SLOT, NAMES
from canon import canon
from ids import SEQ as HELP
from seq2 import SEQ2
fit=json.load(open('fit_out4.json'))
im=cv2.imread('/Users/doranchak/projects/github/misc-crypto-mysteries/jackwhitch-cipher/cipher.jpg')
S=1.36; OX=150; OY=520
glyphs=[]
k=0
for r in range(1,9):
    for ci,g in enumerate(fit[str(r)]):
        on=sorted(g['on'].keys(), key=lambda n:(n[0],int(n[1])))
        glyphs.append({'n':k+1,'row':r,'col':ci+1,'C':g['C'],'y2':round(g['y2']),'uy':g['uy'],'xo':g['xo'],
                       'segs':on,'help_id':int(HELP[k]),'cls':int(SEQ2[k])})
        k+=1
# fixes derived from the thread's classes (gap-induced misses)
def fixsegs(n,add):
    g=glyphs[n-1]; s=set(g['segs'])|set(add); g['segs']=sorted(s,key=lambda x:(x[0],int(x[1]))); g['fixed']=add
fixsegs(25,['U3']); fixsegs(27,['U6'])
for g in glyphs:
    c=canon(g['segs']); g['fields']=[c['UL'],c['UR'],c['cu'],c['LL'],c['LR'],c['cl']]
# confidence
from collections import Counter
cc=Counter(g['cls'] for g in glyphs)
for g in glyphs:
    if g['row']==8 or g['n']>=108: g['conf']='low'
    elif cc[g['cls']]>1: g['conf']='high'
    else: g['conf']='medium'
json.dump(glyphs,open('/Users/doranchak/projects/github/misc-crypto-mysteries/jackwhitch-cipher/glyphs.json','w'),indent=1)
# crops from photo
crops={}
for g in glyphs:
    C,y2,uy=g['C'],g['y2'],g['uy']
    x0=(C-78)*S+OX; x1=(C+78)*S+OX; y0=(y2-2*uy-22)*S+OY; y1=(y2+2*uy+22)*S+OY
    a=im[int(max(0,y0)):int(y1), int(max(0,x0)):int(x1)]
    a=cv2.resize(a,(100,int(100*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    ok,buf=cv2.imencode('.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,72])
    crops[g['n']]='data:image/jpeg;base64,'+base64.b64encode(buf.tobytes()).decode()
json.dump(crops,open('crops.json','w'))
print(len(glyphs), sum(len(v) for v in crops.values())//1024,'KB crops')
# annotated overlay on photo (crop region)
ov=im[OY:OY+2380, OX:OX+2850].copy()
for g in glyphs:
    C=(g['C']*S); y2=g['y2']*S; uy=g['uy']*S; xo=g['xo']*S
    for nm in g['segs']:
        (xa,la),(xb,lb)=SLOT[nm]
        A=(int(C+xa*xo),int(y2+(la-2)*uy)); B=(int(C+xb*xo),int(y2+(lb-2)*uy))
        col=(40,40,230) if nm[0]=='U' else (230,120,20)
        cv2.line(ov,A,B,col,5,cv2.LINE_AA)
    cv2.putText(ov,str(g['n']),(int(C)-18,int(y2-2*uy)-16),cv2.FONT_HERSHEY_SIMPLEX,1.0,(0,0,0),5,cv2.LINE_AA)
    cv2.putText(ov,str(g['n']),(int(C)-18,int(y2-2*uy)-16),cv2.FONT_HERSHEY_SIMPLEX,1.0,(0,230,255),2,cv2.LINE_AA)
ov=cv2.resize(ov,(2100,int(2100*ov.shape[0]/ov.shape[1])),interpolation=cv2.INTER_AREA)
cv2.imwrite('/Users/doranchak/projects/github/misc-crypto-mysteries/jackwhitch-cipher/annotated.jpg',ov,[cv2.IMWRITE_JPEG_QUALITY,80])
print('done')
