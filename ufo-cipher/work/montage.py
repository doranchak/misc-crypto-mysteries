#!/opt/homebrew/bin/python3.11
"""Per-label montage of all glyph crops (check sheet)."""
import json, sys
from PIL import Image, ImageDraw, ImageFont
from collections import defaultdict
im=Image.open('../page.jpg').convert('RGB')
G=json.load(open('glyphboxes.json'))
lines=[l.split() for l in open('transcription.txt').read().split('\n') if l.strip()]
by=defaultdict(list)
for ln,lw in zip(lines,G):
    for w,gb in zip(ln,lw):
        for c,b in zip(w,gb): by[c].append(b)
f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16)
rows=sorted(by, key=lambda c:-len(by[c])); S=1.5
H=58; out=Image.new('RGB',(1500, len(rows)*H),'white'); d=ImageDraw.Draw(out)
for i,c in enumerate(rows):
    d.text((5,i*H+15),c,fill='red',font=f); x=30
    for b in by[c][:36]:
        x0,y0,x1,y1=b; cy=(y0+y1)//2; cr=im.crop((x0-1,cy-18,x1+2,cy+18)); cr=cr.resize((int(cr.width*S),int(cr.height*S)))
        if x+cr.width>1500: break
        out.paste(cr,(x,i*H)); x+=cr.width+6
out=out.convert('RGB')
out.save(sys.argv[1], quality=82) if sys.argv[1].endswith('.jpg') else out.save(sys.argv[1])
