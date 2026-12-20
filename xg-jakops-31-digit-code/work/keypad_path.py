import sys
from PIL import Image, ImageDraw
s="3010283477292919182827789190318"
pos={'1':(0,0),'2':(1,0),'3':(2,0),'4':(0,1),'5':(1,1),'6':(2,1),'7':(0,2),'8':(1,2),'9':(2,2),'0':(1,3)}
S=120;M=60
im=Image.new('RGB',(2*S+2*M,3*S+2*M),'white');d=ImageDraw.Draw(im)
for k,(x,y) in pos.items(): d.text((M+x*S-4,M+y*S-6),k,fill='gray')
for i in range(len(s)-1):
    a=pos[s[i]];b=pos[s[i+1]]
    c=int(255*i/len(s))
    d.line([(M+a[0]*S,M+a[1]*S),(M+b[0]*S,M+b[1]*S)],fill=(c,0,255-c),width=3)
im.save(sys.argv[1])
