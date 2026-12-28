import json
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont
import os
SP=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
gl=json.load(open(SP+'results/glyphs.json'))
im=Image.open(SP+'images/original.png').convert('RGB')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',13)
cls=defaultdict(list)
for ln,v in gl.items():
    for i,(lab,b) in enumerate(v): cls[lab].append((ln,i,b))
order=sorted(cls,key=lambda k:-len(cls[k]))
H=44
rows=[]
for lab in order:
    tiles=[]
    for ln,i,b in cls[lab]:
        c=im.crop((b[0]-3,b[1]-3,b[2]+3,b[3]+3)); s=H/c.height if c.height>H else 1
        c=c.resize((max(1,int(c.width*s)),max(1,int(c.height*s))))
        tiles.append(c)
    w=70+sum(t.width+4 for t in tiles); row=Image.new('RGB',(w,H+4),'white')
    ImageDraw.Draw(row).text((2,14),f'{lab} {len(tiles)}',fill='red',font=font)
    x=70
    for t in tiles: row.paste(t,(x,2)); x+=t.width+4
    rows.append(row)
# two sheets
half=len(rows)//2
for n,part in enumerate([rows[:40],rows[40:]]):
    W=max(r.width for r in part); Ht=sum(r.height for r in part)
    sheet=Image.new('RGB',(W,Ht),'white'); y=0
    for r in part: sheet.paste(r,(0,y)); y+=r.height
    sheet.save(SP+f'results/classes_{n}.png'); print(sheet.size)
