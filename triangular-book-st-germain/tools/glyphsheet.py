import sys, json
from PIL import Image, ImageDraw, ImageFont
G=json.load(open(sys.argv[1])); fulldir=sys.argv[2]; out=sys.argv[3]; N=int(sys.argv[4]) if len(sys.argv)>4 else 14
order=['a','b','c','d','e','f','g','h','i','j','l','m','n','o','p','q','r','s','t','u','v','x','y','z','&','pour']
cache={}
def img(scan):
    if scan not in cache: cache[scan]=Image.open(f'{fulldir}/{scan}.jpg').convert('RGB')
    return cache[scan]
CH=72; rows=[]
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',28)
for k in order:
    if k not in G: continue
    v=G[k]
    # spread samples across pages
    step=max(1,len(v)//N); pick=v[::step][:N]
    tiles=[]
    for e in pick:
        x0,y0,x1,y1=e['box']; pad=4
        c=img(e['scan']).crop((x0-pad,y0-pad,x1+pad,y1+pad))
        s=CH/c.height; c=c.resize((max(1,int(c.width*s)),CH))
        tiles.append((c,f"{e['page']}.{e['line']}"))
    W=70+sum(t[0].width+10 for t in tiles)
    row=Image.new('RGB',(W,CH+22),'white'); d=ImageDraw.Draw(row)
    d.text((8,20),k,fill='black',font=font); x=70
    sf=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',12)
    for c,l in tiles:
        row.paste(c,(x,0)); d.text((x,CH+4),l,fill=(120,0,0),font=sf); x+=c.width+10
    rows.append(row)
W=max(r.width for r in rows); H=sum(r.height+6 for r in rows)
sheet=Image.new('RGB',(W,H),'white'); y=0
for r in rows: sheet.paste(r,(0,y)); y+=r.height+6
sheet.save(out, quality=85); print(sheet.size)
