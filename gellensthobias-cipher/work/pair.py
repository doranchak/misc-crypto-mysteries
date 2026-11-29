import sys, gallery
from PIL import Image
P=sys.argv[1]; lines=sys.argv[2].split(','); out=sys.argv[3]
ims=[]
for ln in lines:
    ims.append(gallery.crop(ln,240,1110,1.45)); ims.append(gallery.crop(ln,1090,1960,1.45))
W=max(i.size[0] for i in ims); H=sum(i.size[1]+6 for i in ims)
o=Image.new('RGB',(W,H),'white'); y=0
for i in ims: o.paste(i,(0,y)); y+=i.size[1]+6
o.save(P+'/'+out); print(o.size)
