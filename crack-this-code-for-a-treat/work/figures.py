"""Draw img/grid.png (the 4 x 23 decryption grid) and img/ciphertext.png (the post as posted)."""
from PIL import Image, ImageDraw, ImageFont
import json,os
HERE=os.path.dirname(os.path.abspath(__file__)); IMG=os.path.join(HERE,'..','img')
m=json.load(open(os.path.join(HERE,'..','results','mapping.json')))
P=m['plaintext'];ORDER=m['order']
F=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',30)
FS=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',15)
FT=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
cw,ch=44,52;x0,y0=60,96
W=x0*2+cw*23;H=y0+ch*4+70
im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
d.text((x0,18),'Lines 2-3 decrypted: 4 rows x 23 columns, columns read bottom-to-top in the order shown',font=FT,fill=(30,30,30))
rank={c:i+1 for i,c in enumerate(ORDER)}
pal=[(255,236,179),(200,230,201),(187,222,251),(248,187,208),(225,190,231),(255,204,188),(178,235,242)]
for c in range(23):
    d.text((x0+c*cw+cw//2,y0-26),str(rank[c]),font=FS,fill=(90,90,90),anchor='mm')
    for r in range(4):
        x=x0+c*cw;y=y0+r*ch
        d.rectangle([x,y,x+cw-2,y+ch-2],fill=pal[c%7],outline=(160,160,160))
        d.text((x+cw//2-1,y+ch//2-1),P[r*23+c],font=F,fill=(20,20,20),anchor='mm')
d.text((x0,y0+4*ch+14),'Small numbers = order in which the columns were read (each column from the bottom up).',font=FS,fill=(80,80,80))
d.text((x0,y0+4*ch+36),'Colours = column number mod 7: the reading order sweeps each colour class from right to left.',font=FS,fill=(80,80,80))
im.save(os.path.join(IMG,'grid.png'))
# ciphertext as posted
L=["QDYGDUETYBKQIJDNQKVIEAUJOK","EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO","TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"]
F2=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',26)
im2=Image.new('RGB',(1000,250),'white');d2=ImageDraw.Draw(im2)
d2.text((30,18),'Crack this code for a treat! :)   (u/mansa, r/codes, 2 Oct 2012)',font=FT,fill=(30,30,30))
for i,l in enumerate(L): d2.text((30,75+i*55),l,font=F2,fill=(20,20,20))
im2.save(os.path.join(IMG,'ciphertext.png'))
print(im.size,im2.size)
