# Render the Wingdings 3 character map (printable ASCII 0x21-0x7E) as a labelled chart.
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
FP='/System/Library/Fonts/Supplemental/Wingdings 3.ttf'
tt=TTFont(FP); cmap=[t for t in tt["cmap"].tables if t.platformID==3][0].cmap
print({chr(k-0xF000):v for k,v in cmap.items() if 0xF061<=k<=0xF07A})
# symbol fonts map 0x21.. to 0xF021..
def code(c):
    o=ord(c)
    return chr(0xF000+o) if (0xF000+o) in cmap else c
f=ImageFont.truetype(FP,64,encoding='symb'); lab=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',20)
chars=[chr(i) for i in range(0x21,0x7F)]
cols=16; W=100; H=110
img=Image.new('RGB',(cols*W,((len(chars)+cols-1)//cols)*H),'white'); d=ImageDraw.Draw(img)
for i,c in enumerate(chars):
    x=(i%cols)*W; y=(i//cols)*H
    d.rectangle([x,y,x+W-1,y+H-1],outline='#ccc')
    d.text((x+4,y+2),c,font=lab,fill='#c00')
    d.text((x+18,y+22),code(c),font=f,fill='black')
img.save('work3/wingdings3_chart.png'); print(img.size)
