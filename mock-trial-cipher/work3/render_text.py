# Render a string in Wingdings 3 (each char), with labels; usage: render_text.py out.png "chars"
import sys
from PIL import Image, ImageDraw, ImageFont
FP='/System/Library/Fonts/Supplemental/Wingdings 3.ttf'
f=ImageFont.truetype(FP,120,encoding='symb'); lab=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',26)
s=sys.argv[2]; W=170
img=Image.new('RGB',(W*len(s),200),'white'); d=ImageDraw.Draw(img)
for i,c in enumerate(s):
    o=ord(c)
    d.text((i*W+6,2),c if c!=' ' else 'sp',font=lab,fill='#c00')
    d.text((i*W+20,40),chr(0xF000+o) if o<0x100 else c,font=f,fill='black')
img.save(sys.argv[1])
