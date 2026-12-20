# Straightened column strips from hand-placed anchors; also V-orientation (rotated CCW) line images.
from PIL import Image, ImageDraw
import numpy as np
n=np.asarray(Image.open('img/original_norm.png'))
H,W=n.shape
ys=[120,320,520,720,920,1120,1200,1253,1306]
A={1:[267,263,263,263,270,280,285,290,292],
   2:[218,218,220,223,230,243,247,250,252],
   3:[170,170,173,180,187,193,198,203,205],
   4:[115,120,122,130,140,147,155,163,166],
   5:[73,78,80,88,95,100,115,127,130],
   6:[40,42,47,55,62,72,80,90,93]}
half=24
lines=[]
for c in range(1,7):
    xs=np.interp(np.arange(H),ys,A[c])
    strip=np.full((H,2*half),255,np.uint8)
    for y in range(H):
        x=int(round(xs[y]));lo=x-half;hi=x+half
        a=max(lo,0);b=min(hi,W)
        strip[y,a-lo:b-lo]=n[y,a:b]
    Image.fromarray(strip).save('work/strip_c%d.png'%c)
    v=Image.fromarray(strip).rotate(90,expand=True)  # CCW -> V orientation line
    lines.append(v)
# V-orientation stacked line images, split into 3 horizontal parts
for part,(a,b) in enumerate([(0,460),(420,880),(840,1306)]):
    out=Image.new('RGB',((b-a)*3,6*(2*half*3+10)),'white')
    d=ImageDraw.Draw(out)
    for i,v in enumerate(lines):
        p=v.crop((a,0,b,2*half)).resize(((b-a)*3,2*half*3),Image.LANCZOS)
        out.paste(p,(0,i*(2*half*3+10)))
        d.text((2,i*(2*half*3+10)+2),'L%d x%d'%(i+1,a),fill=(255,0,0))
    out.save('/private/tmp/claude-501/s/133932649247/scratchpad/V%d.png'%part)
