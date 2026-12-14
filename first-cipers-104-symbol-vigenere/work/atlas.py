#!/opt/homebrew/bin/python3.11
"""Montage of every occurrence of each transcribed symbol class, labelled letter/sentence/rel/residue."""
import sys; sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageFont
from tr import toks
from boxes import BOXES, BANDS
from collections import defaultdict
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
assert len(flat)==len(glyph)
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16)
def crop(i):
    li,(x0,x1)=flat[i]; y0,y1=BANDS[li]
    c=im.crop((x0-12,y0,x1+12,y1)); h=150; c=c.resize((max(1,int(c.width*h/c.height)),h))
    return c
groups=defaultdict(list)
for i,g in enumerate(glyph): groups[g].append(i)
order=sorted(groups,key=lambda g:(-len(groups[g]),g))
sel=[g for g in order if len(groups[g])>1] if len(sys.argv)<3 else sys.argv[2].split(',')
rows=[]
for g in sel:
    cells=[]
    for i in groups[g]:
        c=crop(i); W=max(c.width,110); cell=Image.new('L',(W,180),255); cell.paste(c,(0,0))
        d=ImageDraw.Draw(cell); d.text((2,152),f"{plain[i]} S{sent[i]+1}r{rel[i]} m{rel[i]%4}",font=font,fill=0)
        cells.append(cell)
    lab=Image.new('L',(120,180),255); ImageDraw.Draw(lab).text((4,80),g,font=font,fill=0)
    W=120+sum(c.width+8 for c in cells); row=Image.new('L',(W,180),255); row.paste(lab,(0,0)); x=120
    for c in cells: row.paste(c,(x,0)); x+=c.width+8
    rows.append(row)
W=max(r.width for r in rows); H=sum(r.height+6 for r in rows)
out=Image.new('L',(W,H),255); y=0
for r in rows: out.paste(r,(0,y)); y+=r.height+6
out.save(sys.argv[1]); print(out.size)
