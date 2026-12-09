from PIL import Image, ImageOps
import numpy as np, json
from scipy import ndimage
LET='ALLAHISGREAT'   # 12 glyphs, run-order
def prep(p,box):
    im=Image.open(p).convert('L'); w,h=im.size
    c=ImageOps.autocontrast(im.crop((int(w*box[0]),int(h*box[1]),int(w*box[2]),int(h*box[3]))))
    ink=np.array(c)<110
    lab,n=ndimage.label(ink); sz=ndimage.sum(ink,lab,range(1,n+1))
    for i,s in enumerate(sz,1):
        if s>15000: ink[lab==i]=False
    return ink
def runs_of(ink,b,xlo,xhi):
    sub=ink[b[0]:b[1],xlo:xhi]; BH=b[1]-b[0]; col=sub.sum(axis=0); on=col>0
    rr=[];s=None
    for i,v in enumerate(on):
        if v and s is None:s=i
        if not v and s is not None: rr.append((s,i)); s=None
    if s is not None: rr.append((s,len(col)))
    out=[]
    for r in rr:
        if r[1]-r[0]<6 or col[r[0]:r[1]].sum()<40: continue
        ys=np.where(sub[:,r[0]:r[1]].any(axis=1))[0]
        if len(ys)==0 or (ys.max()-ys.min())<0.40*BH: continue
        out.append(r)
    return sub,out
def width(sub,r):
    cell=sub[:,r[0]:r[1]]
    ys,xs=np.where(cell); cell=cell[ys.min():ys.max()+1,xs.min():xs.max()+1]
    e=ndimage.distance_transform_edt(np.pad(cell,1))[1:-1,1:-1]
    v=np.sort(e[cell])[::-1]
    return float(v[:max(4,len(v)//4)].mean())
PAGES=[('Brokaw','pg54-54.png',(0.05,0.10,0.98,0.80),150,1800),
       ('NY Post','pg53-53.png',(0.05,0.10,0.98,0.80),200,1700),
       ('Daschle','pg55-55.png',(0.06,0.10,0.80,0.70),80,1200),
       ('Leahy','pg56-56.png',(0.06,0.08,0.80,0.72),80,1200)]
out={}
for name,path,box,xlo,xhi in PAGES:
    ink=prep(path,box)
    pr=ink[:,xlo:xhi].sum(axis=1); on=pr>3; bs=[];s=None
    for i,v in enumerate(on):
        if v and s is None:s=i
        if not v and s is not None:
            if i-s>15: bs.append((s,i))
            s=None
    hit=None
    for b in bs:
        sub,rr=runs_of(ink,b,xlo,xhi)
        if len(rr)==12: hit=(b,sub,rr)      # ALLAH IS GREAT = 12 glyphs
    if not hit: print(name,'no 12-glyph line found'); continue
    b,sub,rr=hit
    ws=[width(sub,r) for r in rr]
    med=float(np.median(ws))
    rel={LET[i]+str(i): round(ws[i]/med,3) for i in range(12)}
    out[name]=dict(band=b, rel=rel,
                   A_ALLAH1=round(ws[0]/med,3), A_ALLAH2=round(ws[3]/med,3),
                   A_GREAT=round(ws[10]/med,3), T_GREAT=round(ws[11]/med,3))
    print(f'{name:9s} band={b}  A(ALLAH#1)={ws[0]/med:.2f}  A(ALLAH#2)={ws[3]/med:.2f}  '
          f'A(GREAT)={ws[10]/med:.2f}  T(GREAT)={ws[11]/med:.2f}   line spread max/min={max(ws)/min(ws):.2f}')
json.dump(out,open('allah_line.json','w'),indent=1)
