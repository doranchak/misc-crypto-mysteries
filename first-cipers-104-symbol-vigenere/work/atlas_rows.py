#!/opt/homebrew/bin/python3.11
"""One montage row per key residue (m0/m1, m2, m3): one crop per (letter, symbol) pair, sorted by letter."""
import sys; sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageFont
from tr import toks
from boxes import BOXES, BANDS
PT="HEY EVERYONE | I TOOK SOME INSPIRATION FROM VINEGRE SQUARE WHEN MAKING THIS | HAPPY DECODING | THERE ARE ONE HUNDRED FOUR UNIQUE CHARACTERS"
plain=[c for c in PT if c.isalpha()]
glyph=[t for t in toks if t not in ('|','||')]
rel=[];sent=[];r=0;si=0
for t in toks:
    if t=='||': r=0; si+=1; continue
    if t=='|': continue
    rel.append(r); sent.append(si); r+=1
im=Image.open('../results/seg/rot.jpg').convert('L')
flat=[(li,b) for li,l in enumerate(BOXES) for b in l]
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',15)
def crop(i):
    li,(x0,x1)=flat[i]; y0,y1=BANDS[li]
    c=im.crop((x0-8,y0,x1+8,y1)); h=110; return c.resize((max(1,int(c.width*h/c.height)),h))
rows=[]
for name,res in (('m0/m1',(0,1)),('m2',(2,)),('m3',(3,))):
    seen={}
    for i,(p,g) in enumerate(zip(plain,glyph)):
        if rel[i]%4 in res and (p,g) not in seen: seen[(p,g)]=i
    cells=[]
    for (p,g),i in sorted(seen.items()):
        c=crop(i); W=max(c.width,90); cell=Image.new('L',(W,135),255); cell.paste(c,(0,0))
        ImageDraw.Draw(cell).text((2,113),f"{p} S{sent[i]+1}r{rel[i]}",font=font,fill=0); cells.append(cell)
    # wrap
    line=[];W=0;lines=[]
    for c in cells:
        if W+c.width>1500: lines.append(line); line=[];W=0
        line.append(c); W+=c.width+6
    lines.append(line)
    for k,l in enumerate(lines):
        row=Image.new('L',(1580,135),255); ImageDraw.Draw(row).text((2,55),name if k==0 else '',font=font,fill=0); x=70
        for c in l: row.paste(c,(x,0)); x+=c.width+6
        rows.append(row)
out=Image.new('L',(1580,sum(r.height+8 for r in rows)),255); y=0
for r in rows: out.paste(r,(0,y)); y+=r.height+8
out.save(sys.argv[1]); print(out.size)
