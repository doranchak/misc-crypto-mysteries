# Render Wingdings 3 high range 0x80-0xFF with the Windows-1252 character each code stands for.
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
FP='/System/Library/Fonts/Supplemental/Wingdings 3.ttf'
tt=TTFont(FP); cmap=[t for t in tt["cmap"].tables if t.platformID==3][0].cmap
f=ImageFont.truetype(FP,56,encoding='symb'); lab=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf',18)
codes=list(range(0x80,0x100))
cols=16; W=100; H=100
img=Image.new('RGB',(cols*W,((len(codes)+cols-1)//cols)*H),'white'); d=ImageDraw.Draw(img)
names=[]
for i,o in enumerate(codes):
    x=(i%cols)*W; y=(i//cols)*H
    try: ch=bytes([o]).decode('cp1252')
    except: ch='?'
    d.rectangle([x,y,x+W-1,y+H-1],outline='#ccc')
    d.text((x+3,y+1),f'{o:02X} {ch}',font=lab,fill='#c00')
    if 0xF000+o in cmap: d.text((x+20,y+26),chr(0xF000+o),font=f,fill='black'); names.append(f'{o:02X}{ch}={cmap[0xF000+o]}')
img.save('work3/wingdings3_chart_hi.png'); print(' '.join(names))
