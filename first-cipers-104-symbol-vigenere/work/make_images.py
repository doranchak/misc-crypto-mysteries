#!/opt/homebrew/bin/python3.11
"""Images for the report: per-occurrence glyph crops, one palette crop per symbol, a lettered overlay of the
deskewed photo, and a hand-vs-Unicode comparison for the alchemical row."""
import sys, json, os; sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageFont
from tr import toks, glyphs
from boxes import BOXES, BANDS
K=json.load(open('../results/key_table.json'))
PT=K['plaintext']; plain=[c for c in PT if c.isalpha()]
ROW='aabc'; rows=[];pos=0
for t in toks:
    if t=='||': pos=0; continue
    if t=='|': continue
    rows.append(ROW[pos%4]); pos+=1
rot=Image.open('../results/seg/rot.jpg').convert('L')
flat=[(li,b) for li,l in enumerate(BOXES) for b in l]
os.makedirs('../img/g',exist_ok=True); os.makedirs('../img/sym',exist_ok=True)
def crop(i,h=96,pad=10):
    li,(x0,x1)=flat[i]; y0,y1=BANDS[li]
    c=rot.crop((x0-pad,y0+10,x1+pad,y1-10))
    c=c.point(lambda v: 255 if v>200 else v)   # whiten paper a bit
    return c.resize((max(1,int(c.width*h/c.height)),h),Image.LANCZOS)
seen={}
meta=[]
for i,g in enumerate(glyphs):
    c=crop(i); c.save(f'../img/g/{i:03d}.png',optimize=True)
    if g not in seen: seen[g]=i; c.save(f'../img/sym/{g}.png',optimize=True)
    meta.append(dict(i=i,sym=g,row=rows[i],plain=plain[i],w=c.width))
json.dump(meta,open('../results/glyph_meta.json','w'))
# overlay
col={'a':(31,119,180),'b':(214,96,39),'c':(44,160,44)}
ov=rot.convert('RGB').crop((40,300,3960,2140)); d=ImageDraw.Draw(ov,'RGBA')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',54)
slips={s[0] for s in K['slips']}
for i,(li,(x0,x1)) in enumerate(flat):
    y0,y1=BANDS[li]; c=col[rows[i]]
    d.rectangle((x0-40,y0-300+5,x1-40,y1-300-5),outline=c+(255,),width=5)
    lab=plain[i]+('*' if i in slips else '')
    tw=d.textlength(lab,font=font); d.rectangle((x0-40,y1-300-62,x0-40+tw+12,y1-300-4),fill=(255,255,255,220))
    d.text((x0-34,y1-300-64),lab,font=font,fill=c+(255,))
ov.thumbnail((1800,1800)); ov.save('../img/overlay.jpg',quality=88)
print('overlay',ov.size)
