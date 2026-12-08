# Figures for the report: hole overlay on the Glitches card drawing, crops of the two coded lines.
import json
from PIL import Image, ImageDraw
h=json.load(open('work/holes.json'))
im=Image.open('images/glitches-punch-card.png').convert('RGB')
card=im.crop((250,540,940,900)); sc=1.4
card=card.resize((int(card.width*sc),int(card.height*sc)),Image.LANCZOS)
d=ImageDraw.Draw(card)
pts=[('stub',p) for p in h['stub']]+[('body',p) for p in h['body']]
pts.sort(key=lambda t:(t[1][1]//20,t[1][0]))
for i,(k,(x,y)) in enumerate(pts):
    X=(x-250)*sc; Y=(y-540)*sc
    col=(36,125,224) if k=='body' else (244,114,48)
    d.ellipse([X-11,Y-15,X+11,Y+15],outline=col,width=3)
d.line([(0,(607-540)*sc),(card.width,(607-540)*sc)],fill=(244,114,48),width=1)
card.save('images/holes-overlay.png')
im.crop((0,300,580,380)).save('images/glitches-symbol-line.png')
Image.open('images/post-monster-zip-code.png').crop((0,186,580,262)).save('images/zip-digits.png')
print('ok', card.size)
