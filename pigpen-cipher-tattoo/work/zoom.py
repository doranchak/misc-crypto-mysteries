import os, sys
from PIL import Image, ImageDraw
k=int(sys.argv[1]); a=int(sys.argv[2]); b=int(sys.argv[3]); out=sys.argv[4]; sc=int(sys.argv[5]) if len(sys.argv)>5 else 3
D=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
P=Image.open(f'{D}/m_g{k}.png'); G=Image.open(f'{D}/m16_{k}.png')
c=Image.new('L',(b-a,220),255)
c.paste(P.crop((a,20,b,125)),(0,0)); c.paste(G.crop((a,20,b,125)),(0,110))
d=ImageDraw.Draw(c)
for x in range(0,b-a):
    if (a+x)%10==0: d.line([(x,0),(x,3 if (a+x)%50 else 8)],fill=0)
    if (a+x)%100==0: d.text((x+2,8),str(a+x),fill=0)
c=c.resize((c.width*sc,c.height*sc),Image.LANCZOS); c.save(out)
