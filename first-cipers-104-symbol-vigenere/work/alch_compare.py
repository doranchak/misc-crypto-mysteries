#!/opt/homebrew/bin/python3.11
"""Hand-drawn row-gamma glyphs next to the Unicode Alchemical Symbols they copy (Apple Symbols font)."""
import json
from PIL import Image, ImageDraw, ImageFont
meta=json.load(open('../results/glyph_meta.json'))
first={}
for m in meta:
    if m['row']=='c' and (m['plain'],m['sym']) not in first: first[(m['plain'],m['sym'])]=m['i']
CP={'A':0x1F701,'C':0x1F703,'E':0x1F705,'H':0x1F708,'K':0x1F70B,'M':0x1F70D,'N':0x1F70E,'O':0x1F70F,'R':0x1F715,'S':0x1F716,'T':0x1F717,'Y':0x1F71C}
sym=ImageFont.truetype('/System/Library/Fonts/Apple Symbols.ttf',78)
lab=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',18)
items=[(L,s,i) for (L,s),i in sorted(first.items()) if L in CP]
cw=118; out=Image.new('L',(cw*len(items)+10,270),255); d=ImageDraw.Draw(out)
for k,(L,s,i) in enumerate(items):
    x=5+k*cw; g=Image.open(f'../img/g/{i:03d}.png').convert('L'); g.thumbnail((110,96)); out.paste(g,(x+(110-g.width)//2,4))
    d.text((x+20,100),chr(CP[L]),font=sym,fill=0)
    d.text((x+8,205),f"{L}  U+{CP[L]:X}",font=lab,fill=0); d.text((x+8,230),f"offset {CP[L]-0x1F701-(ord(L)-65):+d}",font=lab,fill=90)
out.save('../img/alchemical-compare.png'); print(out.size)
