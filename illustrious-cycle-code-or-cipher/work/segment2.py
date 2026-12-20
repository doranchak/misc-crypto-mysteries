"""Per-column glyph boxes from the vertical ink profile, fitted to the transcription glyph count.
Writes work/glyph_boxes.json: {col: [[y0,y1,x0,x1,code],...]} in original-photo coordinates."""
from PIL import Image, ImageDraw
import numpy as np, json, sys
n=np.asarray(Image.open('img/original_norm.png')).astype(float); H,W=n.shape
ANCH={1:[(120,267),(320,263),(520,263),(720,263),(920,270),(1120,280),(1200,285),(1253,290),(1306,292)],
 2:[(120,218),(320,218),(520,220),(720,223),(920,230),(1120,243),(1200,247),(1253,250),(1306,252)],
 3:[(120,170),(320,170),(520,173),(720,180),(920,187),(1120,193),(1200,198),(1253,203),(1306,205)],
 4:[(120,115),(320,120),(520,122),(720,130),(920,140),(1120,147),(1200,155),(1253,163),(1306,166)],
 5:[(120,73),(320,78),(520,80),(720,88),(920,95),(1060,98),(1150,114),(1253,127),(1306,130)],
 6:[(120,40),(320,42),(520,47),(720,55),(920,62),(1120,72),(1200,80),(1253,90),(1306,93)]}
ys=None
A={k:v for k,v in ANCH.items()}
def cxs(c):
    yy=[a for a,b in ANCH[c]]; xx=[b for a,b in ANCH[c]]
    return np.interp(np.arange(H),yy,xx)
src=[l for l in open('work/transcription_v1.txt').read().splitlines() if l and not l.startswith('#')]
fix=json.load(open('work/seg_fix.json')) if len(sys.argv)>1 else {}
out={}
for c in range(1,7):
    codes=[ch for ch in src[c-1] if ch!=' ']
    N=len(codes)
    cx=cxs(c)
    band=np.zeros(H); xl=np.zeros(H,int); xr=np.zeros(H,int)
    for y in range(H):
        lo=int(cx[y])-21; hi=int(cx[y])+21
        row=n[y,max(0,lo):min(W,hi)]<175
        band[y]=row.sum()
    ink=band>0
    segs=[];y=0
    while y<H:
        if ink[y]:
            s=y
            while y<H and (ink[y] or (y+1<H and ink[y+1])): y+=1
            segs.append([s,y])
        y+=1
    segs=[s for s in segs if band[s[0]:s[1]].sum()>=3]
    # user fixes: forced split rows / merges
    for yy in fix.get(str(c),{}).get('split',[]):
        for i,s in enumerate(segs):
            if s[0]<yy<s[1]: segs[i:i+1]=[[s[0],yy],[yy+1,s[1]]]; break
    for yy in fix.get(str(c),{}).get('merge',[]):
        for i in range(len(segs)-1):
            if segs[i][1]<=yy<=segs[i+1][0]: segs[i:i+2]=[[segs[i][0],segs[i+1][1]]]; break
    for yy in fix.get(str(c),{}).get('drop',[]):
        segs=[sg for sg in segs if not (sg[0]-1<=yy<=sg[1]+1)]
    cuts=fix.get(str(c),{}).get('split',[])
    while len(segs)>N:
        gaps=[segs[i+1][0]-segs[i][1]+0.02*(segs[i+1][1]-segs[i][0]) + (1e6 if any(segs[i][1]<=yy<=segs[i+1][0]+1 for yy in cuts) else 0) for i in range(len(segs)-1)]
        i=int(np.argmin(gaps)); segs[i:i+2]=[[segs[i][0],segs[i+1][1]]]
    while len(segs)<N:
        hs=[s[1]-s[0] for s in segs]; i=int(np.argmax(hs)); s=segs[i]
        mid=s[0]+4+int(np.argmin(band[s[0]+4:s[1]-4])); segs[i:i+1]=[[s[0],mid],[mid+1,s[1]]]
    res=[]
    for (a,b),code in zip(segs,codes):
        xs=[]
        for y in range(a,b+1):
            lo=int(cx[y])-21; r=np.nonzero(n[y,max(0,lo):min(W,lo+42)]<175)[0]
            if r.size: xs+= [lo+r.min(), lo+r.max()]
        x0,x1=(min(xs),max(xs)) if xs else (int(cx[a])-8,int(cx[a])+8)
        res.append([int(a),int(b),int(x0),int(x1),code])
    out[c]=res
    print(c,N,len(segs))
json.dump(out,open('work/glyph_boxes.json','w'))
# render check images
im=Image.open('img/original_norm.png').convert('RGB')
for c in range(1,7):
    tiles=[]
    for a,b in [(0,440),(430,870),(860,1306)]:
        x0=int(min(b for a,b in A[c]))-35; x1=int(max(b for a,b in A[c]))+35
        t=im.crop((x0,a,x1,b)); sc=3; t=t.resize((t.size[0]*sc,t.size[1]*sc),Image.LANCZOS); d=ImageDraw.Draw(t)
        for i,(y0,y1,gx0,gx1,code) in enumerate(out[c]):
            if y1<a or y0>b: continue
            r=((gx0-x0)*sc-2,(y0-a)*sc-2,(gx1-x0)*sc+2,(y1-a)*sc+2)
            d.rectangle(r,outline=(255,0,0)); d.text((r[2]+4,r[1]),'%d %s'%(i,code),fill=(0,0,255))
        tiles.append(t)
    o=Image.new('RGB',(sum(t.size[0]+10 for t in tiles),max(t.size[1] for t in tiles)),'white'); x=0
    for t in tiles: o.paste(t,(x,0)); x+=t.size[0]+10
    o.save('/private/tmp/claude-501/s/133932649247/scratchpad/seg_c%d.png'%c)
