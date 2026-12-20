# draw auto boxes with indices on each straightened column, laid out in 3 segments (orig orientation)
from PIL import Image, ImageDraw
import json, numpy as np, sys
boxes=json.load(open('work/boxes_raw.json'))
im=Image.open('img/original_norm.png').convert('RGB')
for c in sys.argv[1:]:
    bs=boxes[c]
    W=im.size[0]
    # crop a band around column
    xs=[ (b['x0']+b['x1'])/2 for b in bs]
    segs=[(0,440),(430,870),(860,1306)]
    tiles=[]
    for a,b in segs:
        x0=int(min(xs))-40; x1=int(max(xs))+40
        t=im.crop((max(0,x0),a,min(W,x1),b)); sc=3
        t=t.resize((t.size[0]*sc,t.size[1]*sc),Image.LANCZOS); d=ImageDraw.Draw(t)
        for i,bb in enumerate(bs):
            if bb['y1']<a or bb['y0']>b: continue
            r=((bb['x0']-max(0,x0))*sc,(bb['y0']-a)*sc,(bb['x1']-max(0,x0))*sc,(bb['y1']-a)*sc)
            d.rectangle(r,outline=(255,0,0)); d.text((r[2]+3,r[1]),str(i),fill=(0,0,255))
        tiles.append(t)
    out=Image.new('RGB',(sum(t.size[0]+10 for t in tiles),max(t.size[1] for t in tiles)),'white'); x=0
    for t in tiles: out.paste(t,(x,0)); x+=t.size[0]+10
    out.save('/private/tmp/claude-501/s/133932649247/scratchpad/box_c%s.png'%c)
