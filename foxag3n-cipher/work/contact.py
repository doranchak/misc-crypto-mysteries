import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from collections import defaultdict
im=Image.open('cipher.png').convert('L')
G=json.load(open('work/glyphs.json'))
by=defaultdict(list)
for g in G: by[g['ch']].append(g)
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',28)
rows=sorted(by.items(),key=lambda kv:(kv[0].lower(),kv[0]))
H=110;W=1900
sheet=Image.new('L',(W,H*len(rows)),255);d=ImageDraw.Draw(sheet)
for r,(ch,gs) in enumerate(rows):
    d.text((10,r*H+35),repr(ch),font=font,fill=0)
    x=90
    for g in gs:
        x0,y0,x1,y1=g['box'];c=im.crop((x0-3,y0-3,x1+3,y1+3))
        s=min(1,96/c.size[1]);c=c.resize((max(1,int(c.size[0]*s)),max(1,int(c.size[1]*s))))
        if x+c.size[0]>W: break
        sheet.paste(c,(x,r*H+5));x+=c.size[0]+8
    d.line((0,r*H+H-1,W,r*H+H-1),fill=200)
sheet.save('work/contact.png')
print(len(G),'glyphs',len(rows),'symbols')
