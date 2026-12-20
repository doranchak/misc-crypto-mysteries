from PIL import Image, ImageDraw
import numpy as np
n=np.asarray(Image.open('img/original_norm.png'))
H,W=n.shape
cols=np.load('work/col_centers.npy',allow_pickle=True).item()
half=26
for c,cent in cols.items():
    ks=sorted(cent); xs=np.interp(np.arange(H),ks,[cent[k] for k in ks])
    strip=np.full((H,2*half),255,np.uint8)
    for y in range(H):
        x=int(round(xs[y])); lo=x-half; hi=x+half
        row=np.full(2*half,255,np.uint8)
        a=max(lo,0);b=min(hi,W)
        row[a-lo:b-lo]=n[y,a:b]
        strip[y]=row
    Image.fromarray(strip).save('work/strip_c%d.png'%c)
    seg=330; parts=[]
    for i,y0 in enumerate(range(0,H,seg)):
        p=Image.fromarray(strip[y0:y0+seg]).resize((2*half*3,min(seg,H-y0)*3),Image.LANCZOS)
        parts.append((y0,p))
    out=Image.new('RGB',(len(parts)*(2*half*3+40),seg*3),'white')
    d=ImageDraw.Draw(out)
    for i,(y0,p) in enumerate(parts):
        out.paste(p,(i*(2*half*3+40),0))
        d.text((i*(2*half*3+40)+2,2),'%d'%y0,fill=(255,0,0))
    d.rectangle((0,0,8,8),fill=(255,0,0))
    out.save('/private/tmp/claude-501/s/133932649247/scratchpad/col%d.png'%c)
