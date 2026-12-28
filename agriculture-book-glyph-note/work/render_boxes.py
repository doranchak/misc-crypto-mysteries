import json, sys
from PIL import Image, ImageDraw, ImageFont
import os
SP=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
boxes=json.load(open(SP+'results/'+(sys.argv[1] if len(sys.argv)>1 else 'boxes_auto.json')))
im=Image.open(SP+'images/original.png').convert('RGB')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',20)
S=2
for name,gl in boxes.items():
    if not gl: continue
    y0=min(g[1] for g in gl)-4; y1=max(g[3] for g in gl)+4
    crop=im.crop((40,y0,1024,y1)).resize((984*S,(y1-y0)*S),Image.LANCZOS)
    canvas=Image.new('RGB',(984*S,(y1-y0)*S+28),'white'); canvas.paste(crop,(0,28))
    d=ImageDraw.Draw(canvas)
    for i,g in enumerate(gl):
        x0=(g[0]-40)*S; x1=(g[2]-40)*S
        d.rectangle([x0,28+(g[1]-y0)*S,x1,28+(g[3]-y0)*S],outline=(255,0,0))
        d.text((x0,2),str(i+1),fill=(200,0,0),font=font)
    canvas.save(SP+f'results/strips/strip_{name}.jpg',quality=82)
