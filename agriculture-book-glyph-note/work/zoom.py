import json, sys
from PIL import Image, ImageDraw, ImageFont
import os
SP=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
boxes=json.load(open(SP+'results/boxes_auto.json'))
im=Image.open(SP+'images/original.png').convert('RGB')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16)
reqs=sys.argv[2:]  # e.g. B4:13 B4:15
tiles=[]
for r in reqs:
    ln,i=r.split(':'); g=boxes[ln][int(i)-1]
    c=im.crop((g[0]-6,g[1]-6,g[2]+6,g[3]+6)); S=4
    c=c.resize((c.width*S,c.height*S),Image.LANCZOS)
    t=Image.new('RGB',(c.width,c.height+20),'white'); t.paste(c,(0,20)); ImageDraw.Draw(t).text((2,1),r,fill='red',font=font)
    tiles.append(t)
W=sum(t.width for t in tiles)+10*len(tiles); H=max(t.height for t in tiles)
out=Image.new('RGB',(W,H),'white'); x=0
for t in tiles: out.paste(t,(x,0)); x+=t.width+10
out.save(SP+'results/'+sys.argv[1])
