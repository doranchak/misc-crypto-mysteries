import sys
from PIL import Image, ImageDraw, ImageFont
im=Image.open('img/ccw_full.jpg')
x0,y0,x1,y1=map(int,sys.argv[1:5]); out=sys.argv[5]
c=im.crop((x0,y0-40,x1,y1)).copy(); d=ImageDraw.Draw(c)
f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',26)
for x in range((x0//50+1)*50, x1, 50):
    X=x-x0; d.line([(X,0),(X,30 if x%100 else 40)],fill='red',width=2)
    if x%100==0: d.text((X+2,0),str(x),font=f,fill='red')
c.save(out)
