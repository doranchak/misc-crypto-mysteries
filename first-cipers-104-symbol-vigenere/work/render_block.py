#!/opt/homebrew/bin/python3.11
"""Render a Unicode range with the first font (of a list) that has each code point; label with code + letter offset."""
import sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
FONTS=['/System/Library/Fonts/Apple Symbols.ttf','/System/Library/Fonts/Supplemental/STIXTwoMath.otf','/System/Library/Fonts/Supplemental/STIXGeneral.otf','/System/Library/Fonts/Menlo.ttc','/System/Library/Fonts/Supplemental/Arial Unicode.ttf']
cmaps=[]
for f in FONTS:
    try:
        t=TTFont(f,fontNumber=0); cm=t.getBestCmap(); cmaps.append((f,set(cm)))
    except Exception as e: pass
start=int(sys.argv[1],16); count=int(sys.argv[2]); out=sys.argv[3]; base=int(sys.argv[4],16) if len(sys.argv)>4 else start
cols=13; cw=110; ch=130
img=Image.new('L',(cols*cw,((count+cols-1)//cols)*ch),255); d=ImageDraw.Draw(img)
lab=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',14)
for i in range(count):
    cp=start+i; x=(i%cols)*cw; y=(i//cols)*ch
    f=next((f for f,s in cmaps if cp in s),None)
    L=chr(65+(cp-base)) if 0<=cp-base<26 else ''
    d.text((x+4,y+108),f"{cp:X} {L}",font=lab,fill=0)
    if f:
        fn=ImageFont.truetype(f,72); d.text((x+15,y+10),chr(cp),font=fn,fill=0)
img.save(out); print(img.size)
