import json, sys
from PIL import Image, ImageDraw, ImageFont
im=Image.open('img/rotated180.jpg').convert('RGB')
runs=json.load(open('results/runs.json'))
S='/private/tmp/claude-501/s/386591563603/scratchpad/'
f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 40)
for L in sys.argv[1:]:
    r=runs[L]
    y0=min(b[1] for b in r)-50; y1=max(b[3] for b in r)+10
    x0=max(0,min(b[0] for b in r)-20); x1=min(3024,max(b[2] for b in r)+20)
    c=im.crop((x0,y0,x1,y1)); d=ImageDraw.Draw(c)
    for i,(a,t,b,bt) in enumerate(r):
        d.rectangle((a-x0,t-y0,b-x0,bt-y0),outline=(255,0,0),width=3)
        d.text((a-x0,0),str(i),fill=(0,0,255),font=f)
    c.save(S+f't26_runs{L}.jpg')
