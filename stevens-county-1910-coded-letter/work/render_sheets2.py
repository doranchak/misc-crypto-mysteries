import json, os
from PIL import Image, ImageDraw, ImageFont
toks=json.load(open('work/tokens_auto.json'))
RAW={'p1':'source/14.tif','p2':'source/15.tif'}
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16)
fontb=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',20)
S=1.7; W=1880
os.makedirs('work/sheets2',exist_ok=True)
for p in ['p1','p2']:
    im=Image.open(RAW[p]).convert('L')
    lines=sorted(set(t['line'] for t in toks if t['page']==p))
    rows=[]
    for L in lines:
        ts=[t for t in toks if t['page']==p and t['line']==L]
        ymid=sorted((t['y0']+t['y1'])//2 for t in ts)[len(ts)//2]
        y0=ymid-48; y1=ymid+40
        rh=int((y1-y0)*S)+22
        row=Image.new('L',(W,rh),255); d=ImageDraw.Draw(row); x=50
        d.text((2,10),f'{L}',fill=0,font=fontb)
        for t in ts:
            c=im.crop((t['x0']-3,y0,t['x1']+3,y1)); c=c.resize((int(c.width*S),int(c.height*S)))
            if x+c.width>W:
                rows.append(row); row=Image.new('L',(W,rh),255); d=ImageDraw.Draw(row); x=50; d.text((2,10),f'{L}+',fill=0,font=fontb)
            row.paste(c,(x,0)); d.rectangle([x,0,x+c.width-1,c.height-1],outline=190)
            d.text((x+2,c.height+2),str(t['idx']),fill=0,font=font)
            x+=c.width+10
        rows.append(row)
    for k in range(0,len(rows),5):
        rs=rows[k:k+5]; H=sum(r.height+8 for r in rs)
        sh=Image.new('L',(W,H),255); y=0
        for r in rs: sh.paste(r,(0,y)); y+=r.height+8
        sh.save(f'work/sheets2/{p}_{k//5:02d}.png')
    print(p,len(rows))
